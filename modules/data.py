import os
import tomllib
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parents[1]
METALPRICE_URL = "https://api.metalpriceapi.com/v1/timeframe"
GOLD_CSV_PATH = BASE_DIR / "or.csv"
SILVER_CSV_PATH = BASE_DIR / "argent.csv"

METALS = {
    "Or": {"symbol": "XAU", "pair": "XAU/USD", "path": GOLD_CSV_PATH},
    "Argent": {"symbol": "XAG", "pair": "XAG/USD", "path": SILVER_CSV_PATH},
}


def _read_monthly_csv(path, name):
    frame = pd.read_csv(path)
    if frame.empty:
        raise ValueError(f"{path.name} ne contient aucune donnée.")

    date_columns = [column for column in frame.columns if str(column).strip().lower() in {"date", "datetime"}]
    if len(date_columns) != 1:
        raise ValueError(f"{path.name} doit contenir une seule colonne Date.")

    date_column = date_columns[0]
    price_columns = [
        column
        for column in frame.columns
        if column != date_column
        and str(column).strip().lower() in {"price", "price_usd_per_troy_ounce", "value", "close"}
    ]
    if len(price_columns) != 1:
        raise ValueError(f"{path.name} doit contenir une seule colonne de prix reconnue.")
    price_column = price_columns[0]

    dates = pd.to_datetime(frame[date_column], errors="raise")
    prices = pd.to_numeric(frame[price_column], errors="raise")
    if dates.isna().any() or prices.isna().any():
        raise ValueError(f"{path.name} contient des dates ou des prix manquants.")
    if not np.isfinite(prices.to_numpy(dtype=float)).all() or (prices <= 0).any():
        raise ValueError(f"{path.name} contient des prix invalides.")

    month_dates = pd.DatetimeIndex(dates.dt.to_period("M").dt.to_timestamp())
    if month_dates.has_duplicates:
        raise ValueError(f"{path.name} contient plusieurs observations pour un même mois.")

    normalized = frame.copy()
    normalized[date_column] = month_dates
    normalized[price_column] = prices.to_numpy(dtype=float)
    series = pd.Series(prices.to_numpy(dtype=float), index=month_dates, name=name).sort_index()
    return series, normalized.sort_values(date_column), date_column, price_column


def _metalprice_api_key():
    with (BASE_DIR / "config.toml").open("rb") as config_file:
        config = tomllib.load(config_file)
    try:
        api_key = config["Metalprice"]["api_key_metal"]
    except (KeyError, TypeError) as error:
        raise ValueError("La clé MetalpriceAPI est absente de config.toml.") from error
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError("La clé MetalpriceAPI dans config.toml est vide.")
    return api_key.strip()


def _download_metalprice_currency(start, end, api_key, symbol):
    values = []
    chunk_start = start
    while chunk_start <= end:
        chunk_end = min(chunk_start + timedelta(days=364), end)
        response = requests.get(
            METALPRICE_URL,
            params={
                "start_date": chunk_start.isoformat(),
                "end_date": chunk_end.isoformat(),
                "base": "USD",
                "currencies": symbol,
            },
            headers={"X-API-KEY": api_key},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            raise RuntimeError(f"MetalpriceAPI : réponse JSON inattendue ({type(payload).__name__}).")
        if payload.get("success") is not True:
            error = payload.get("error")
            if isinstance(error, dict):
                details = error.get("info") or error.get("message") or str(error)
            else:
                details = str(error or payload)
            raise RuntimeError(f"MetalpriceAPI : {details}")

        rates = payload.get("rates")
        if not isinstance(rates, dict):
            raise ValueError("Réponse MetalpriceAPI invalide : historique absent.")

        for day, quotes in rates.items():
            if not isinstance(quotes, dict):
                raise ValueError(f"Réponse MetalpriceAPI invalide pour le {day}.")
            try:
                value = quotes.get(f"USD{symbol}")
                if value is None:
                    value = 1 / float(quotes[symbol])
                values.append((pd.Timestamp(day), float(value)))
            except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
                raise ValueError(f"Cotation {symbol} absente pour le {day}.") from error

        chunk_start = chunk_end + timedelta(days=1)

    if not values:
        return pd.Series(dtype=float, name=symbol)
    series = pd.Series(dict(values), dtype=float, name=symbol).sort_index()
    if not np.isfinite(series.to_numpy()).all() or (series <= 0).any():
        raise ValueError(f"MetalpriceAPI a renvoyé des prix invalides pour {symbol}.")
    return series


def _replace_month(frame, date_column, price_column, month, value):
    month_rows = pd.to_datetime(frame[date_column]).dt.to_period("M").dt.to_timestamp() == month
    if month_rows.any():
        frame.loc[month_rows, price_column] = value
    else:
        row = {column: pd.NA for column in frame.columns}
        row[date_column] = month
        row[price_column] = value
        frame = pd.concat([frame, pd.DataFrame([row])], ignore_index=True)
    frame[date_column] = pd.to_datetime(frame[date_column]).dt.to_period("M").dt.to_timestamp()
    return frame.sort_values(date_column).reset_index(drop=True)


def update_monthly_prices(today=None):
    update_date = pd.Timestamp(today or date.today()).date()
    month_start = update_date.replace(day=1)
    month = pd.Timestamp(month_start)

    files = {}
    for name, config in METALS.items():
        files[name] = _read_monthly_csv(config["path"], name)

    api_key = _metalprice_api_key()
    updates = {}
    averages = {}
    for name, config in METALS.items():
        try:
            daily_prices = _download_metalprice_currency(
                month_start,
                update_date,
                api_key,
                config["symbol"],
            )
        except requests.RequestException as error:
            raise RuntimeError(f"MetalpriceAPI indisponible pour {name} : {error}") from error

        daily_prices = daily_prices.loc[
            (daily_prices.index >= pd.Timestamp(month_start))
            & (daily_prices.index <= pd.Timestamp(update_date))
        ]
        if daily_prices.empty:
            raise RuntimeError(f"MetalpriceAPI n'a renvoyé aucune cotation pour {name} ce mois-ci.")
        monthly_average = float(daily_prices.mean())
        if not np.isfinite(monthly_average) or monthly_average <= 0:
            raise ValueError(f"MetalpriceAPI a renvoyé une moyenne mensuelle invalide pour {name}.")

        _, frame, date_column, price_column = files[name]
        updates[name] = (
            config["path"],
            _replace_month(frame, date_column, price_column, month, monthly_average),
            date_column,
        )
        averages[name] = monthly_average

    temporary_files = []
    try:
        for path, frame, date_column in updates.values():
            temporary_path = path.with_name(f".{path.name}.tmp")
            temporary_files.append((temporary_path, path))
            output = frame.copy()
            output[date_column] = pd.to_datetime(output[date_column]).dt.strftime("%Y-%m-%d")
            output.to_csv(temporary_path, index=False)
        for temporary_path, path in temporary_files:
            temporary_path.replace(path)
    finally:
        for temporary_path, _ in temporary_files:
            if temporary_path.exists():
                temporary_path.unlink()

    return averages


def _demo_data(years, end):
    rng = np.random.default_rng(7)
    final_month = pd.Timestamp(end).to_period("M").to_timestamp()
    idx = pd.date_range(end=final_month, periods=int(years * 12) + 1, freq="MS")
    gold = 1300 * np.exp(np.cumsum(rng.normal(0.004, 0.035, len(idx))))
    silver = 17 * np.exp(
        np.cumsum(0.6 * np.diff(np.log(gold), prepend=0) + rng.normal(0.001, 0.045, len(idx)))
    )
    return pd.DataFrame({"Or": gold, "Argent": silver}, index=idx)


def _load_prices(years, end):
    if years <= 0:
        raise ValueError("La période doit être positive.")
    if os.environ.get("GOLD_APP_DEMO") == "1":
        prices = _demo_data(years, end)
        return prices, {"Or": "Démo synthétique mensuelle", "Argent": "Démo synthétique mensuelle"}

    gold, _, _, _ = _read_monthly_csv(GOLD_CSV_PATH, "Or")
    silver, _, _, _ = _read_monthly_csv(SILVER_CSV_PATH, "Argent")
    prices = pd.concat([gold, silver], axis=1).dropna().sort_index()

    end_date = pd.Timestamp(end)
    start_month = (end_date - pd.DateOffset(years=years)).to_period("M").to_timestamp()
    end_month = end_date.to_period("M").to_timestamp()
    prices = prices.loc[(prices.index >= start_month) & (prices.index <= end_month)]
    if len(prices) < 2:
        raise ValueError("Les CSV ne contiennent pas assez de mois communs pour l'analyse.")

    return prices, {"Or": "or.csv (mensuel)", "Argent": "argent.csv (mensuel)"}


def load_prices(years=10, end=None):
    end = end or date.today()
    try:
        return _load_prices(years, end)
    except (OSError, ValueError, RuntimeError) as error:
        return pd.DataFrame(), {"_warning": f"Lecture des CSV mensuels impossible : {error}"}


def last_year(df):
    return df.loc[df.index >= df.index[-1] - pd.DateOffset(years=1)]
