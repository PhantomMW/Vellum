import streamlit as st
import plotly.graph_objects as go

from src.core.utils import render_html, safe_int


CHART_FONT = dict(family="Inter, -apple-system, sans-serif", size=12.5, color="#A1A1AA")
GRID_COLOR = "rgba(255, 255, 255, 0.06)"
SURFACE_BG = "#111114"
PLOTLY_CONFIG = {"displayModeBar": False}


def apply_editorial_layout(fig, title="", height=400):
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(family="Inter, sans-serif", size=15, color="#F4F4F5"),
            x=0.02,
            xanchor="left",
        ),
        paper_bgcolor=SURFACE_BG,
        plot_bgcolor="rgba(0, 0, 0, 0)",
        font=CHART_FONT,
        height=height,
        margin=dict(l=28, r=28, t=54, b=32),
        legend=dict(
            font=dict(color="#D4D4D8", size=12),
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(showgrid=False, zeroline=False, color="#A1A1AA"),
        yaxis=dict(showgrid=True, gridcolor=GRID_COLOR, zeroline=False, color="#71717A"),
    )
    return fig


def render_charts(result):
    render_html(
        """
        <div style="margin-bottom: 14px;">
            <div class="mono-label" style="font-size: 10.5px; color: #D8B46C; text-transform: uppercase; letter-spacing: 0.08em;">03 / Visual Telemetry</div>
            <h3 style="font-size: 20px; font-weight: 600; margin: 3px 0 0 0; color: #F4F4F5;">Interactive Analytics</h3>
        </div>
        """
    )

    resume = safe_int(result.get("resume_score", 0))
    ats = safe_int(result.get("ats_score", 0))
    job = safe_int(result.get("job_match", 0))
    grammar = safe_int(result.get("grammar_score", 0))
    formatting = safe_int(result.get("formatting_score", 0))
    keywords = safe_int(result.get("keyword_score", 0))

    categories = ["Resume", "ATS", "Job Match", "Grammar", "Format", "Keywords"]
    values = [resume, ats, job, grammar, formatting, keywords]
    bar_colors = ["#D8B46C", "#E5C585", "#34D399", "#60A5FA", "#A1A1AA", "#C29B52"]

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        fig_bar = go.Figure(
            data=[
                go.Bar(
                    x=categories,
                    y=values,
                    text=[f"{v}%" for v in values],
                    textposition="outside",
                    textfont=dict(family="JetBrains Mono, monospace", size=12, color="#E4E4E7"),
                    marker=dict(
                        color=bar_colors,
                        line=dict(color="rgba(255, 255, 255, 0.08)", width=1),
                        cornerradius=6,
                    ),
                    hovertemplate="<b>%{x}</b><br>Score: %{y}%<extra></extra>",
                )
            ]
        )
        fig_bar.update_layout(yaxis=dict(range=[0, 115]))
        apply_editorial_layout(fig_bar, "Vector Benchmark", 400)
        st.plotly_chart(fig_bar, width="stretch", config=PLOTLY_CONFIG)

    with col2:
        radar = go.Figure()
        radar.add_trace(
            go.Scatterpolar(
                r=values + [values[0]],
                theta=categories + [categories[0]],
                fill="toself",
                fillcolor="rgba(216, 180, 108, 0.16)",
                line=dict(color="#D8B46C", width=2),
                marker=dict(size=6, color="#F4EFE6"),
                name="Profile",
            )
        )
        radar.update_layout(
            paper_bgcolor=SURFACE_BG,
            plot_bgcolor="rgba(0, 0, 0, 0)",
            font=CHART_FONT,
            height=400,
            margin=dict(l=78, r=78, t=54, b=36),
            title=dict(
                text="<b>Competency Footprint</b>",
                font=dict(family="Inter, sans-serif", size=15, color="#F4F4F5"),
                x=0.02,
                xanchor="left",
            ),
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    gridcolor=GRID_COLOR,
                    color="#71717A",
                    tickfont=dict(size=10),
                ),
                angularaxis=dict(
                    gridcolor=GRID_COLOR,
                    color="#D4D4D8",
                    tickfont=dict(size=11.5),
                ),
            ),
        )
        st.plotly_chart(radar, width="stretch", config=PLOTLY_CONFIG)

    render_html("<div style='height: 10px;'></div>")

    hard = len(result.get("hard_skills") or [])
    soft = len(result.get("soft_skills") or [])
    missing = len(result.get("missing_skills") or [])

    col3, col4 = st.columns(2, gap="medium")

    with col3:
        if (hard + soft + missing) > 0:
            pie = go.Figure(
                data=[
                    go.Pie(
                        labels=["Hard Skills", "Soft Skills", "Missing Skills"],
                        values=[hard, soft, missing],
                        hole=0.64,
                        marker=dict(
                            colors=["#D8B46C", "#60A5FA", "#F87171"],
                            line=dict(color=SURFACE_BG, width=3),
                        ),
                        textposition="auto",
                        textinfo="percent",
                        insidetextfont=dict(family="JetBrains Mono, monospace", size=12, color="#09090B"),
                        outsidetextfont=dict(family="JetBrains Mono, monospace", size=12, color="#E4E4E7"),
                        hovertemplate="<b>%{label}</b>: %{value} (%{percent})<extra></extra>",
                    )
                ]
            )
            apply_editorial_layout(pie, "Skills Composition", 390)
            pie.update_layout(xaxis=dict(visible=False), yaxis=dict(visible=False))
            st.plotly_chart(pie, width="stretch", config=PLOTLY_CONFIG)
        else:
            render_html(
                """
                <div class="studio-card" style="height: 390px; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #71717A; text-align: center; padding: 24px;">
                    <div style="font-size: 14px; font-weight: 600; color: #F4F4F5;">Skills Composition</div>
                    <div style="font-size: 12.5px; margin-top: 6px;">No skill breakdown data available for this audit.</div>
                </div>
                """
            )

    with col4:
        sim_ats = safe_int(st.session_state.get("simulated_ats_score", ats))
        has_sim_lift = sim_ats > ats

        indicator_kwargs = dict(
            mode="gauge+number+delta" if has_sim_lift else "gauge+number",
            value=sim_ats if has_sim_lift else ats,
            number={"suffix": "%", "font": {"family": "JetBrains Mono, monospace", "size": 40, "color": "#F4F4F5"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#52525B", "tickwidth": 1},
                "bar": {"color": "#34D399" if has_sim_lift else "#D8B46C", "thickness": 0.28},
                "bgcolor": "rgba(255, 255, 255, 0.04)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 50], "color": "rgba(248, 113, 113, 0.16)"},
                    {"range": [50, 70], "color": "rgba(216, 180, 108, 0.16)"},
                    {"range": [70, 85], "color": "rgba(96, 165, 250, 0.16)"},
                    {"range": [85, 100], "color": "rgba(52, 211, 153, 0.18)"},
                ],
                "threshold": {
                    "line": {"color": "#D8B46C", "width": 3},
                    "thickness": 0.75,
                    "value": ats,
                },
            },
        )
        if has_sim_lift:
            indicator_kwargs["delta"] = {
                "reference": ats,
                "increasing": {"color": "#34D399"},
                "suffix": "% projected",
                "font": {"family": "JetBrains Mono, monospace", "size": 14},
            }

        gauge = go.Figure(go.Indicator(**indicator_kwargs))
        gauge_title = "ATS Projected Index (Simulator)" if has_sim_lift else "ATS Readiness Index"
        gauge.update_layout(
            title=dict(
                text=f"<b>{gauge_title}</b>",
                font=dict(family="Inter, sans-serif", size=15, color="#F4F4F5"),
                x=0.02,
                xanchor="left",
            ),
            paper_bgcolor=SURFACE_BG,
            font=CHART_FONT,
            height=390,
            margin=dict(l=36, r=36, t=64, b=32),
        )
        st.plotly_chart(gauge, width="stretch", config=PLOTLY_CONFIG)

    st.divider()
