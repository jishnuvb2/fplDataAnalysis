import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from highlight_text import fig_text
from mplsoccer import PyPizza, FontManager
import plotly.express as px
from plotly.subplots import make_subplots
from config import metrics_definition

#********* Styling ******

font_normal = FontManager('https://raw.githubusercontent.com/googlefonts/roboto/main/'
                          'src/hinted/Roboto-Regular.ttf')
font_italic = FontManager('https://raw.githubusercontent.com/googlefonts/roboto/main/'
                          'src/hinted/Roboto-Italic.ttf')
font_bold = FontManager('https://raw.githubusercontent.com/google/fonts/main/apache/robotoslab/'
                        'RobotoSlab[wght].ttf')

#************** 1v1 Compare *******************

# function that returns the mask for the selected player
def get_player(df, player):
    web_name, team_bracket = player.split(" (")
    team = team_bracket.rstrip(")")
    web_name = web_name.strip()
    team = team.strip()

    mask = df["web_name"] == web_name
    if team:
        mask &= df["team"] == team
    return df[mask]

# function that builds the pizza plot
def returnPizzaContainer(player_df, player1_df, player2_df, metric):
    params = metrics_definition[metric]
    min_range = player_df[params].min().tolist()
    max_range = player_df[params].max().tolist()
    values1 = player1_df[params].values.flatten().tolist()
    values2 = player2_df[params].values.flatten().tolist()
    baker = PyPizza(
        params=params,                  # list of parameters
        min_range=min_range,
        max_range=max_range,
        background_color="#EBEBE9",     # background color
        straight_line_color="#222222",  # color for straight lines
        straight_line_lw=1,             # linewidth for straight lines
        last_circle_lw=1,               # linewidth of last circle
        last_circle_color="#222222",    # color of last circle
        other_circle_ls="-.",           # linestyle for other circles
        other_circle_lw=1               # linewidth for other circles
    )
    fig, ax = baker.make_pizza(
        values1,                     # list of values
        compare_values=values2,    # comparison values
        figsize=(8, 8),             # adjust figsize according to your need
        kwargs_slices=dict(
            facecolor="#1A78CF", edgecolor="#222222",
            zorder=2, linewidth=1
        ),                          # values to be used when plotting slices
        kwargs_compare=dict(
            facecolor="#FF9300", edgecolor="#222222",
            zorder=2, linewidth=1,
        ),
        kwargs_params=dict(
            color="#000000", fontsize=12,
            fontproperties=font_normal.prop, va="center"
        ),                          # values to be used when adding parameter
        kwargs_values=dict(
            color="#000000", fontsize=12,
            fontproperties=font_normal.prop, zorder=3,
            bbox=dict(
                edgecolor="#000000", facecolor="cornflowerblue",
                boxstyle="round,pad=0.2", lw=1
            )
        ),                          # values to be used when adding parameter-values labels
        kwargs_compare_values=dict(
            color="#000000", fontsize=12, fontproperties=font_normal.prop, zorder=3,
            bbox=dict(edgecolor="#000000", facecolor="#FF9300", boxstyle="round,pad=0.2", lw=1)
        ),                          # values to be used when adding parameter-values labels
    )

    p1_name = player1_df["web_name"].iloc[0]
    p2_name = player2_df["web_name"].iloc[0]

    # add title
    fig_text(
        0.515, 0.99, f"<{p1_name}> vs <{p2_name}>", size=17, fig=fig,
        highlight_textprops=[{"color": '#1A78CF'}, {"color": '#EE8900'}],
        ha="center", fontproperties=font_bold.prop, color="#000000"
    )

    return fig



def render_1v1_compare():
    st.title("1v1 Player Comparision")
    player_df = st.session_state.player_df
    metric_list = ["Overall", "Attack", "Defence", "Captaincy"]
    display_options = player_df["web_name"] + " (" + player_df["team"] + ")"

    col1, col2, col3 = st.columns(3)

    with col1:
        player1 = st.selectbox(
            "Select Player 1",
            options=display_options,
            index=None,
            placeholder="Select Player 1",
        )

    with col2:
        player2 = st.selectbox(
            "Select Player 2",
            options=display_options,
            index=None,
            placeholder="Select Player 2",
        )

    with col3:
        metric = st.selectbox(
            "Select Comparison Metric", options=metric_list, index=None
        )

    both_selected = player1 is not None and player2 is not None and metric is not None    
    if st.button("Generate Chart", disabled=not both_selected):
        player1_df = get_player(player_df, player1)
        player2_df = get_player(player_df, player2)
        fig = returnPizzaContainer(player_df, player1_df, player2_df, metric)
        st.pyplot(fig)

        p1 = player1_df.iloc[0]
        p2 = player2_df.iloc[0]

        st.write(
            f"Next 5 fixtures for {player1} are "
            f"{p1['opp1']}, {p1['opp2']}, {p1['opp3']}, {p1['opp4']}, {p1['opp5']}"
        )

        st.write(
            f"Next 5 fixtures for {player2} are "
            f"{p2['opp1']}, {p2['opp2']}, {p2['opp3']}, {p2['opp4']}, {p2['opp5']}"
        )


#****************************Charts Page*********************************************

def draw_chart(df, x_axis, y_axis, color, hover_fields):
    fig = px.scatter(
        df,
        x=x_axis,
        y=y_axis,
        color=color,
        hover_name= "web_name",
        hover_data= hover_fields,
        title= f"{x_axis} vs {y_axis}",
        symbol="in_my_team",
        symbol_map= {
        True: "star",     # Or use strings like "True" if your column data type is text
        False: "circle"
        }
    )
    # make my players slightly bigger
    fig.for_each_trace(
        lambda trace: trace.update(marker=dict(size=12)) if ("True" in str(trace.name) or "true" in str(trace.name)) else None
    )
    
    fig.update_layout(
    title_x=0.5,  # Centers the title text
    title_font=dict(size=20, family="Roboto, sans-serif"),
    )
    return fig

def render_charts(mode='advanced'):
    # Create two columns with a 3:7 ratio (30% and 70%)
    col1, col2 = st.columns([3, 7])
    if mode == 'advanced':
        player_df = st.session_state.player_df
        team_df = st.session_state.team_df
    else:
        player_df = st.session_state.fplPlayers
        team_df = st.session_state.fplTeams
    with col1:
        # filter section
        position = st.multiselect(
            "Filter Player Positions",
            ["GKP", "DEF", "MID", "FWD"],
            default=["GKP", "DEF", "MID", "FWD"],
            wrap=True
        )

        team = st.multiselect(
            "Choose teams or select all",
            team_df["short_name"].unique(),
            default=[],
            wrap=True
        )

        price_range = st.slider(
            "Set Price Range",
            0.0,20.0,(4.0, 16.0)
        )

    filters_selected = position is not None and team is not None and price_range is not None

    with col2:
        # the actual chart goes here
        if filters_selected:
            mask_position = player_df["element_type"].isin(position)
            mask_team = player_df["team"].isin(team)
            mask_price = (player_df["now_cost"] >= price_range[0]) & (
                player_df["now_cost"] <= price_range[1]
            )
            combined_mask = mask_position & mask_team & mask_price
            filtered_players = player_df[combined_mask]

        col2_1, col2_2 = st.columns(2)
        with col2_1:
            # get the x and y axis
            x_axis = st.selectbox(
                "Choose your X Axis",
                options = player_df.columns.to_list(),
                index=None 
            )

            color = st.selectbox(
                "Color By",
                options= player_df.columns.to_list(),
                index=None,
                placeholder= "Segregate the output by this column"
            )

        with col2_2:
            y_axis = st.selectbox(
                "Choose your Y Axis",
                options = player_df.columns.to_list(),
                index=None 
            )

            

            hover_fields = st.multiselect(
                "Chose data to appear on hover",
                options=player_df.columns.to_list(),
                default=["now_cost", "selected_by_percent"],
                wrap=True
            )

        axis_selected = x_axis is not None and y_axis is not None and color is not None and hover_fields is not None
        
    if st.button("Generate Chart", disabled=not axis_selected or not filters_selected):
        fig = draw_chart(filtered_players, x_axis, y_axis, color, hover_fields)
        st.plotly_chart(fig, use_container_width=True)

# ******************Team Analysis******************
def render_team_analysis():
    # show the team_df in a dataframe

    team_df = st.session_state.team_df.sort_values(
        by="position", 
        ascending=True
    )
    player_df = st.session_state.player_df

    default_cols = [
        'position', 'short_name', 'Attack Score', 'Defensive Score', 'PBSh',
        'XG/Game', 'G-XG', 'XGC/Game', 'GC-XGC', 'Next 5 Def', 'Next 5 Att', 'F1', 'F2', 'F3', 'F4', 'F5',
        'fdr_sum_next_5',
    ]

    # 1. Higher value = Green (top 6), Lower value = Red (bottom 6)
    higher_is_better = ['Attack Score', 'PBSh', 'XG/Game', 'GC-XGC', 'Next 5 Def']

    # 2. Lower value = Green (best 6), Higher value = Red (worst 6)
    lower_is_better = ['fdr_sum_next_5', 'Defensive Score', 'XGC/Game', 'G-XG', 'Next 5 Att']
    two_dec_cols = [
    'Attack Score', 'Defensive Score', 'XG/Game', 'G-XG', 
    'XGC/Game', 'GC-XGC', 'Next 5 Def', 'Next 5 Att', 'PBSh'
    ]
    int_cols = ['fdr_sum_next_5']
    def style_top_bottom_6(col: pd.Series, reverse: bool = False):
        green_mask = col.rank(ascending=reverse, method="min") <= 6
        red_mask = col.rank(ascending=not reverse, method="min") <= 6

        return [
            "background-color: #b7f5d0; color: #0a3622;" if g
            else "background-color: #ffb3c1; color: #590d22;" if r
            else ""
            for g, r in zip(green_mask, red_mask)
        ]

    styled_team_df = (
        team_df.style
        .apply(style_top_bottom_6, subset=higher_is_better, reverse=False, axis=0)
        .apply(style_top_bottom_6, subset=lower_is_better, reverse=True, axis=0)
        .format("{:.2f}", subset=two_dec_cols, na_rep="-")
        .format("{:.0f}", subset=int_cols, na_rep="-")
    )

    st.dataframe(
        styled_team_df,
        column_order=default_cols,
        height=738,
        hide_index=True
    )

    # allow the user to select team(s) and analayze players of that
    team = st.multiselect(
        "Choose teams to view players of that team",
        team_df["short_name"].unique(),
        default=[],
        wrap=True
    )

    position = st.multiselect(
            "Filter Player Positions",
            ["GKP", "DEF", "MID", "FWD"],
            default=["GKP", "DEF", "MID", "FWD"],
            wrap=True
        )

    player_default_cols = ['web_name', 'now_cost', 'element_type', 'total_points', 'form',
                           'selected_by_percent', 'expected_goal_involvements', 'goal_involvements',
                           'attacking_index', 'defensive_index', 'defensive_contribution', '5gw_attack_score',
                           '5gw_defense_score']

    if st.button(
        "See players of selected teams",
        disabled= len(team) == 0
    ):
        st.dataframe(
            player_df[(player_df['team'].isin(team)) & (player_df['element_type'].isin(position))],
            hide_index=True,
            column_order= player_default_cols
        )

# ***************** My Players *************************

def render_my_players():
    player_df = st.session_state.player_df
    my_players = player_df[player_df['in_my_team'] == True]
    myPlayerCols = [
        'web_name', 'now_cost', 'form', 'selected_by_percent', 'attacking_index', 'defensive_index', '5gw_attack_score',
        '5gw_defense_score', 'opp_1_att_score', 'opp_1_def_score', 'F1'
    ]
    st.dataframe(
        my_players,
        column_order=myPlayerCols,
        hide_index=True,
        height=563
        )


#****Home Page*******

def render_home_page():
    
    player_df = st.session_state.player_df
    team_df = st.session_state.team_df
    
    # general statistics
    # most transferred in player and most transferred out player
    most_transferred_in = player_df.sort_values(by='transfers_in_event', ascending=False).head(5)
    most_transferred_out = player_df.sort_values(by='transfers_out_event', ascending=False).head(5)

    col1,col2 = st.columns(2)
    with col1:
        # top 7 attackers for this gameweek
        st.write("Most Transferred In")
        st.dataframe(
            most_transferred_in,
            column_order=['web_name', 'transfers_in_event', 'selected_by_percent'],
            hide_index=True
        )
        st.write("Top 7 attacking players for this gameweek")
        st.dataframe(
            player_df.sort_values(by="opp_1_att_score", ascending=False).head(7),
            column_order=['web_name','opp_1_att_score', 'F1', 'expected_goal_involvements_per_90'],
            hide_index=True
        )

        # top 7 attackers for the next 5 gameweeks
        st.write("Top 7 attacking players for the next 5 gameweeks")
        st.dataframe(
            player_df.sort_values(by="5gw_attack_score", ascending=False).head(7),
            column_order=['web_name','5gw_attack_score', 'fdr_sum_next_5', 'expected_goal_involvements_per_90', 'selected_by_percent', 'now_cost'],
            hide_index=True
        )


    with col2:
        st.write("Most Transferred Out")
        st.dataframe(
            most_transferred_out,
            column_order=['web_name', 'transfers_out_event', 'selected_by_percent'],
            hide_index=True
        )
        st.write("Top 7 defenders for this gameweek")
        st.dataframe(
            player_df[player_df['element_type'] == 'DEF'].sort_values(by="opp_1_def_score", ascending=False).head(7),
            column_order= ['web_name', 'opp_1_def_score', 'F1', 'defensive_contribution'],
            hide_index=True
        )

        st.write("Top 7 defenders for the next 5 gameweeks")
        st.dataframe(
            player_df[player_df['element_type'] == 'DEF'].sort_values(by="5gw_defense_score", ascending=False).head(7),
            column_order= ['web_name', '5gw_defense_score', 'fdr_sum_next_5', 'defensive_contribution', 'selected_by_percent', 'now_cost'],
            hide_index=True
        )
    
def render_basic_teams():
    team_df = st.session_state.fplTeams
    player_df = st.session_state.fplPlayers
    st.write("TEAM WISE FDR")
    st.dataframe(
        team_df,
        height=738,
        hide_index=True
        )

    st.write("PLAYER TABLES")

    # allow the user to select team(s) and analayze players of that
    team = st.multiselect(
        "Choose teams to view players of that team",
        team_df["short_name"].unique(),
        default=[],
        wrap=True
    )

    position = st.multiselect(
            "Filter Player Positions",
            ["GKP", "DEF", "MID", "FWD"],
            default=["GKP", "DEF", "MID", "FWD"],
            wrap=True
        )
    if st.button(
            "See players of selected teams",
            disabled= len(team) == 0
        ):
        st.dataframe(
            player_df[(player_df['team'].isin(team)) & (player_df['element_type'].isin(position))],
            column_order= ['web_name', 'now_cost', 'total_points', 'threat/90', 'creativity/90'],
            hide_index=True
        )