import pandas as pd


class RadarIndex:
    """The formula of the radar, from the measurements to the ranking; explained in docs/Calculation-Method.md."""

    SCORE_MAX = 100

    @staticmethod
    def latest_values(measurements: pd.DataFrame, year: int | None = None) -> pd.DataFrame:
        rows = measurements
        if year is not None:
            rows = measurements[measurements["year"] <= year]

        rows = rows.sort_values("year")
        return rows.groupby(["country_id", "variable_id"], as_index=False).tail(1)

    @staticmethod
    def normalize(values: pd.Series, direction: int) -> pd.Series:
        low = values.min()
        high = values.max()

        if high == low:
            # TODO(human): every country has the same value (or only one country has data); decide its score
            pass

        scores = (values - low) / (high - low) * RadarIndex.SCORE_MAX

        # direction -1: a lower value is better
        if direction < 0:
            scores = RadarIndex.SCORE_MAX - scores

        return scores

    @staticmethod
    def weighted_mean(frame: pd.DataFrame, keys: list[str]) -> pd.Series:
        frame = frame.assign(weighted_score=frame["score"] * frame["weight"])
        sums = frame.groupby(keys)[["weighted_score", "weight"]].sum()

        # the weights are renormalized over the values present, so a missing value does not pull a country down
        total_weight = sums["weight"].where(sums["weight"] > 0)
        return (sums["weighted_score"] / total_weight).rename("score")

    @staticmethod
    def coverage(scores: pd.DataFrame, variables: pd.DataFrame, dimensions: pd.DataFrame) -> pd.Series:
        # share of the total weight (variable weight x dimension weight) that has a value in the country
        dimension_weights = variables["dimension_id"].map(dimensions.set_index("dimension_id")["weight"])
        effective = (variables["weight"] * dimension_weights).set_axis(variables["variable_id"])

        present = scores.assign(effective=scores["variable_id"].map(effective))
        present = present.groupby("country_id")["effective"].sum()

        return (present / effective.sum() * 100).rename("coverage")

    @staticmethod
    def normalized_scores(tables: dict[str, pd.DataFrame], year: int | None = None) -> pd.DataFrame:
        latest = RadarIndex.latest_values(tables["measurements"], year)
        directions = tables["variables"].set_index("variable_id")["direction"]

        latest["score"] = latest.groupby("variable_id")["value"].transform(
            lambda values: RadarIndex.normalize(values, directions[values.name])
        )

        # a score that cannot be computed counts as a missing value
        latest = latest.dropna(subset=["score"])
        return latest[["country_id", "variable_id", "year", "value", "score"]]

    @staticmethod
    def calculate(tables: dict[str, pd.DataFrame], year: int | None = None) -> dict[str, pd.DataFrame]:
        countries = tables["countries"]
        dimensions = tables["dimensions"]
        variables = tables["variables"]

        # variables
        normalized = RadarIndex.normalized_scores(tables, year)
        variable_scores = normalized.merge(variables[["variable_id", "dimension_id", "weight"]], on="variable_id")

        # dimensions
        dimension_scores = RadarIndex.weighted_mean(variable_scores, ["country_id", "dimension_id"]).reset_index()
        dimension_scores = dimension_scores.merge(dimensions[["dimension_id", "weight"]], on="dimension_id")

        # total of each country
        totals = RadarIndex.weighted_mean(dimension_scores.dropna(subset=["score"]), ["country_id"])
        totals = totals.rename("total").reset_index()
        coverage = RadarIndex.coverage(normalized, variables, dimensions).reset_index()

        # ranking: index = total x country weight; weight 0 leaves the country out
        ranking = countries[["country_id", "country_name", "weight"]]
        ranking = ranking.merge(totals, on="country_id", how="left")
        ranking = ranking.merge(coverage, on="country_id", how="left")
        ranking["index"] = (ranking["total"] * ranking["weight"]).where(ranking["weight"] > 0)
        ranking["position"] = ranking["index"].rank(ascending=False, method="min").astype("Int64")
        ranking = ranking.sort_values(["position", "total"], ascending=[True, False], na_position="last")

        return {
            "variable_scores": variable_scores.drop(columns="weight").reset_index(drop=True),
            "dimension_scores": dimension_scores.drop(columns="weight"),
            "ranking": ranking.reset_index(drop=True),
        }
