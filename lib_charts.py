"""Altair chart helpers with fixed sentiment colors."""

import altair as alt

COLORS = {"Positive": "#34D399", "Neutral": "#94A3B8", "Negative": "#F87171"}


def sentiment_bar(df, x, y, height=260):
    """Vertical bars colored green/gray/red by sentiment class, with tooltips."""
    return (
        alt.Chart(df)
        .mark_bar(cornerRadius=6)
        .encode(
            x=alt.X(f"{x}:N", sort=list(COLORS), title=None),
            y=alt.Y(f"{y}:Q", title=None),
            color=alt.Color(
                f"{x}:N",
                scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                legend=None,
            ),
            tooltip=[x, y],
        )
        .properties(height=height)
    )
