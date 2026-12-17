from __future__ import annotations

import pandas as pd


class RadarIndex:
    """The formula of the radar, from the measurements to the ranking. Pure and static, like the IRS of densurbam3.

    1. Latest value of every country and variable, up to the chosen year.
    2. Min-max across countries to 0-100: 100 is the best country of the variable and 0 the worst, flipped when a lower
       value is better (direction -1). The home country takes part: it is the reference the others are compared with.
    3. A dimension is the weighted mean of its variables and the total the weighted mean of the dimensions; weights are
       renormalized over the values present, so a missing value does not pull a country down (see coverage).
    4. index = total x importance; importance 0 (the home country) leaves the country out of the ranking.
    """

    SCORE_MAX = 100

    @staticmethod
    def latest_values(measurements: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
        rows = measurements if year is None else measurements[measurements["year"] <= year]
        return rows.sort_values("year").groupby(["country_id", "variable_id"], as_index=False).tail(1)

    @staticmethod
    def normalize(values: pd.Series, direction: int) -> pd.Series:
        low, high = values.min(), values.max()
        if high == low:
            # TODO(human): every country has the same value (or only one country has data); decide its score
            pass
        scores = (values - low) / (high - low) * RadarIndex.SCORE_MAX
        return scores if direction > 0 else RadarIndex.SCORE_MAX - scores

    @staticmethod
    def weighted_mean(frame: pd.DataFrame, keys: list[str]) -> pd.Series:
        weighted = frame.assign(weighted_score=frame["score"] * frame["weight"])
        sums = weighted.groupby(keys)[["weighted_score", "weight"]].sum()
        return (sums["weighted_score"] / sums["weight"].where(sums["weight"] > 0)).rename("score")

    @staticmethod
    def coverage(scores: pd.DataFrame, variables: pd.DataFrame, dimensions: pd.DataFrame) -> pd.Series:
        # share of the total weight (variable weight x dimension weight) with a value in the country
        dimension_weight = variables["dimension_id"].map(dimensions.set_index("dimension_id")["weight"])
        effective = (variables["weight"] * dimension_weight).set_axis(variables["variable_id"])
        present = scores.assign(effective=scores["variable_id"].map(effective)).groupby("country_id")["effective"].sum()
        return (present / effective.sum() * 100).rename("coverage")

    @staticmethod
    def normalized_scores(tables: dict[str, pd.DataFrame], year: int | None = None) -> pd.DataFrame:
        latest = RadarIndex.latest_values(tables["measurements"], year)
        directions = tables["variables"].set_index("variable_id")["direction"]
        latest["score"] = latest.groupby("variable_id")["value"].transform(
            lambda values: RadarIndex.normalize(values, directions[values.name])
        )
        # a score that cannot be computed counts as a missing value
        return latest.dropna(subset=["score"])[["country_id", "variable_id", "year", "value", "score"]]

    @staticmethod
    def calculate(tables: dict[str, pd.DataFrame], year: int | None = None) -> dict[str, pd.DataFrame]:
        """variable_scores, dimension_scores and ranking (one row per country, ordered by position)."""
        countries, dimensions, variables = tables["countries"], tables["dimensions"], tables["variables"]
        normalized = RadarIndex.normalized_scores(tables, year)

        variable_scores = normalized.merge(variables[["variable_id", "dimension_id", "weight"]], on="variable_id")
        dimension_scores = (
            RadarIndex.weighted_mean(variable_scores, ["country_id", "dimension_id"])
            .reset_index()
            .merge(dimensions[["dimension_id", "weight"]], on="dimension_id")
        )
        totals = RadarIndex.weighted_mean(dimension_scores.dropna(subset=["score"]), ["country_id"])

        ranking = countries[["country_id", "country_name", "importance"]].merge(
            totals.rename("total").reset_index(), on="country_id", how="left"
        )
        ranking = ranking.merge(
            RadarIndex.coverage(normalized, variables, dimensions).reset_index(), on="country_id", how="left"
        )
        ranking["index"] = (ranking["total"] * ranking["importance"]).where(ranking["importance"] > 0)
        ranking["position"] = ranking["index"].rank(ascending=False, method="min").astype("Int64")
        ranking = ranking.sort_values(["position", "total"], ascending=[True, False], na_position="last")

        return {
            "variable_scores": variable_scores.drop(columns="weight").reset_index(drop=True),
            "dimension_scores": dimension_scores.drop(columns="weight"),
            "ranking": ranking.reset_index(drop=True),
        }
