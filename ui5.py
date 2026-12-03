import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px


# ================= PAGE CONFIG =================

st.set_page_config(
    page_title="Global Mobile Phone Review Analysis",
    page_icon="📱",
    layout="wide"
)


# ================= LOAD DATA =================

df = pd.read_csv("daya.csv")


# Convert date column

if "review_date" in df.columns:
    df["review_date"] = pd.to_datetime(
        df["review_date"]
    )

# ================= AGE GROUPS =================

bins = [0, 20, 30, 40, 50, 60, 100]

labels = [
    "Under 20",
    "20-30",
    "30-40",
    "40-50",
    "50-60",
    "60+"
]


df["age_group"] = pd.cut(
    df["age"],
    bins=bins,
    labels=labels
)


# ================= SIDEBAR =================

with st.sidebar:

    opt = option_menu(
        "Mobile Dashboard",
        [
            "Home",
            "Dataset",
            "Normal Visualization",
            "Advanced Analysis",
            "About"
        ],
        icons=[
            "house",
            "file-text",
            "bar-chart",
            "graph-up",
            "person"
        ],
        default_index=0
    )


    st.divider()


    if opt in [
        "Home",
        "Dataset",
        "Normal Visualization",
        "Advanced Analysis"
    ]:

        st.subheader("🔎 Filters")


        selected_brand = st.multiselect(
            "Select Brand",
            sorted(df["brand"].unique()),
            default=list(df["brand"].unique())
        )


        selected_country = st.multiselect(
            "Select Country",
            sorted(df["country"].unique()),
            default=list(df["country"].unique())
        )


        rating_range = st.slider(
            "Rating Range",
            float(df["rating"].min()),
            float(df["rating"].max()),
            (
                float(df["rating"].min()),
                float(df["rating"].max())
            )
        )


        price_range = st.slider(
            "Price Range",
            int(df["price"].min()),
            int(df["price"].max()),
            (
                int(df["price"].min()),
                int(df["price"].max())
            )
        )



# ================= FILTER DATA =================

if opt != "About":

    filtered_df = df[
        (df["brand"].isin(selected_brand)) &
        (df["country"].isin(selected_country)) &
        (
            df["rating"].between(
                rating_range[0],
                rating_range[1]
            )
        ) &
        (
            df["price"].between(
                price_range[0],
                price_range[1]
            )
        )
    ]

else:

    filtered_df = df.copy()



# ================= HOME =================

if opt == "Home":

    st.title(
        "📱 Global Mobile Phone Review Dashboard"
    )


    col1, col2 = st.columns(2)


    with col1:

        fig = px.pie(
            filtered_df,
            names="brand",
            title="Brand Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


    with col2:

        medals = ["🥇", "🥈", "🥉"]

        top_models = (
            filtered_df
            .groupby("model")
            .agg(
                Avg_Rating=("rating", "mean"),
                Reviews=("rating", "count"),
                Avg_Price=("price", "mean")
            )
            .reset_index()
            .sort_values(
                "Avg_Rating",
                ascending=False
            )
            .head(3)
        )
        st.subheader("🏆 Top 3 Models")


        cols = st.columns(3)
        


        for rank, (_, row) in enumerate(top_models.iterrows()):

            with cols[rank]:

                st.markdown(
                    f"""
                    <div style="
                        background-color:#ffffff;
                        padding:20px;
                        border-radius:15px;
                        text-align:center;
                        box-shadow:0px 4px 10px rgba(0,0,0,0.15);
                        border:1px solid #ddd;
                    ">

                    <h2>{medals[rank]}</h2>

                    <h3>{row['model']}</h3>

                    <p>⭐ Rating</p>
                    <h2>{row['Avg_Rating']:.2f}</h2>

                    <p>📝 Reviews: {row['Reviews']}</p>

                    <p>💰 Price: ${row['Avg_Price']:.0f}</p>

                    </div>
                    """,
                    unsafe_allow_html=True
                )

    

    st.divider()


    st.subheader(
        "Top Model Overview"
    )


    temp = (
        filtered_df
        .groupby("model")["rating"]
        .mean()
        .reset_index()
        .sort_values(
            "rating",
            ascending=False
        )
        .head(10)
    )


    fig = px.bar(
        temp,
        x="model",
        y="rating",
        color="rating",
        text="rating"
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )

    



# ================= DATASET =================

elif opt == "Dataset":

    st.title(
        "Dataset Explorer"
    )


    search = st.text_input(
        "Search Mobile Model"
    )


    temp = filtered_df.copy()


    if search:

        temp = temp[
            temp["model"]
            .str.contains(
                search,
                case=False,
                na=False
            )
        ]


    st.dataframe(
        temp,
        use_container_width=True
    )


    st.download_button(
        "Download Filtered Data",
        temp.to_csv(index=False),
        "mobile_reviews.csv",
        "text/csv"
    )


    st.subheader(
        "Dataset Information"
    )


    tab1, tab2 = st.tabs(
        [
            "Columns",
            "Statistics"
        ]
    )


    with tab1:

        st.write(
            temp.columns
        )


    with tab2:

        st.write(
            temp.describe()
        )
# ==================================================
# NORMAL VISUALIZATION
# ==================================================

elif opt == "Normal Visualization":

    st.title("📊 Normal Visualization")


    tabs = st.tabs(
        [
            "Rating Distribution",
            "Reviews By Brand",
            "Reviews By Country",
            "Top Models",
            "Price vs Rating",
            "Average Price By Brand",
            "Age Analysis"
        ]
    )


    # ================= Rating Distribution =================

    with tabs[0]:

        st.subheader(
            "Rating Distribution By Brand"
        )


        fig = px.histogram(
            filtered_df,
            x="rating",
            color="brand",
            nbins=10
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


        st.subheader(
            "Rating Distribution By Model"
        )


        brand = st.selectbox(
            "Select Brand",
            sorted(filtered_df["brand"].unique()),
            key="rating_brand"
        )


        brand_df = filtered_df[
            filtered_df["brand"] == brand
        ]


        model = st.selectbox(
            "Select Model",
            sorted(brand_df["model"].unique()),
            key="rating_model"
        )


        model_df = brand_df[
            brand_df["model"] == model
        ]


        # chart_type = st.radio(
        #     "Select Chart",
        #     [
        #         "Histogram",
        #         "Pie Chart"
        #     ],
        #     horizontal=True,
        #     key="rating_chart"
        # )


        # if chart_type == "Histogram":

        #     fig = px.histogram(
        #         model_df,
        #         x="rating",
        #         nbins=5,
        #         title=f"{model} Rating Distribution"
        #     )


        # else:

        rating_count = (
                model_df["rating"]
                .value_counts()
                .reset_index()
            )

        rating_count.columns = [
                "Rating",
                "Count"
            ]


        fig = px.pie(
                rating_count,
                names="Rating",
                values="Count",
                hole=0.4,
                title=f"{model} Rating Distribution"
            )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Reviews By Brand =================

    with tabs[1]:

        st.subheader(
            "Reviews By Brand"
        )


        temp = (
            filtered_df["brand"]
            .value_counts()
            .reset_index()
        )


        temp.columns = [
            "Brand",
            "Reviews"
        ]


        fig = px.bar(
            temp,
            x="Brand",
            y="Reviews",
            color="Brand",
            text="Reviews"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


        st.subheader(
            "Average Rating By Brand"
        )


        avg_rating = (
            filtered_df
            .groupby("brand")["rating"]
            .mean()
            .reset_index()
        )


        fig = px.bar(
            avg_rating,
            x="brand",
            y="rating",
            color="rating",
            text=avg_rating["rating"].round(2)
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Reviews By Country =================

    with tabs[2]:

        st.subheader(
            "Reviews By Country"
        )


        brand = st.selectbox(
            "Select Brand",
            sorted(filtered_df["brand"].unique()),
            key="country_brand"
        )


        brand_df = filtered_df[
            filtered_df["brand"] == brand
        ]


        model = st.selectbox(
            "Select Model",
            sorted(brand_df["model"].unique()),
            key="country_model"
        )


        model_df = brand_df[
            brand_df["model"] == model
        ]


        country_review = (
            model_df["country"]
            .value_counts()
            .reset_index()
        )


        country_review.columns = [
            "Country",
            "Reviews"
        ]


        fig = px.bar(
            country_review,
            x="Country",
            y="Reviews",
            color="Reviews",
            text="Reviews",
            title=f"{brand} {model} Reviews By Country"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



        st.subheader(
            "Average Rating By Country"
        )


        rating_country = (
            model_df
            .groupby("country")["rating"]
            .mean()
            .reset_index()
        )


        fig = px.bar(
            rating_country,
            x="country",
            y="rating",
            color="rating",
            text=rating_country["rating"].round(2)
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Top Models =================

    with tabs[3]:

        st.subheader(
            "Top Models By Rating"
        )


        temp = (
            filtered_df
            .groupby("model")["rating"]
            .mean()
            .reset_index()
            .sort_values(
                "rating",
                ascending=False
            )
            .head(10)
        )


        fig = px.bar(
            temp,
            x="model",
            y="rating",
            color="rating",
            text="rating"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Price vs Rating =================

    with tabs[4]:

        st.subheader(
            "Price vs Rating"
        )


        fig = px.scatter(
            filtered_df,
            x="price",
            y="rating",
            color="brand",
            size="rating",
            hover_name="model"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Average Price =================

    with tabs[5]:

        st.subheader(
            "Average Price By Brand"
        )


        temp = (
            filtered_df
            .groupby("brand")["price"]
            .mean()
            .reset_index()
        )


        fig = px.bar(
            temp,
            x="brand",
            y="price",
            color="price",
            text="price"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )

#wsdbw

# ================= Age Analysis =================


    with tabs[6]:

        st.subheader("📱 Mobile Age Analysis")


        if "age" in filtered_df.columns:


            age_option = st.radio(
                "Select Analysis",
                [
                    "Age Group Preference",
                    "Age vs Brand",
                    "Age vs Model",
                    "Age vs Price"
                ],
                horizontal=True
            )


            min_age = filtered_df["age"].min()
            max_age = filtered_df["age"].max()


            # -------- AAge Group Mobile Preference --------

        if age_option == "Age Group Preference":
            st.subheader("👥 Age Group Mobile Preference")
            if "age_group" in filtered_df.columns:
                selected_age = st.selectbox(
                    "Select Age Group",
                    filtered_df["age_group"]
                    .dropna()
                    .unique()
                )


                age_df = filtered_df[
                    filtered_df["age_group"] == selected_age
                ]


                preference = (
                    age_df["brand"]
                    .value_counts()
                    .reset_index()
                )


                preference.columns = [
                    "Brand",
                    "Users"
                ]


                fig = px.bar(
                    preference,
                    x="Brand",
                    y="Users",
                    color="Users",
                    text="Users",
                    title=f"Popular Brands Among {selected_age}"
                )


                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


                st.subheader(
                    "📱 Top Models For This Age Group"
                )


                models = (
                    age_df["model"]
                    .value_counts()
                    .head(5)
                    .reset_index()
                )


                models.columns = [
                    "Model",
                    "Users"
                ]


                fig = px.bar(
                    models,
                    x="Model",
                    y="Users",
                    color="Users",
                    text="Users",
                    title=f"Most Preferred Models ({selected_age})"
                )


                st.plotly_chart(
                    fig,
                    use_container_width=True
                )



            # -------- Age vs Brand --------
        elif age_option == "Age vs Brand":
            brand = st.selectbox(
                    "Select Brand",
                    sorted(filtered_df["brand"].unique()),
                    key="age_brand"
                )


            brand_df = filtered_df[
                filtered_df["brand"] == brand
            ]


            age_brand = (
                brand_df
                .groupby("age")["rating"]
                .mean()
                .reset_index()
            )


            fig = px.line(
                age_brand,
                x="age",
                y="rating",
                markers=True,
                title=f"{brand} - Age vs Average Rating"
            )


            fig.update_xaxes(
                range=[
                    min_age,
                    max_age
                ],
                title="Mobile Age"
            )


            fig.update_yaxes(
                title="Average Rating"
            )


            st.plotly_chart(
                fig,
                use_container_width=True
            )



        # -------- Age vs Model --------

        elif age_option == "Age vs Model":
            brand = st.selectbox(
                    "Select Brand",
                    sorted(filtered_df["brand"].unique()),
                    key="model_age_brand"
                )


            brand_df = filtered_df[
                    filtered_df["brand"] == brand
                ]


            model = st.selectbox(
                    "Select Model",
                    sorted(brand_df["model"].unique()),
                    key="model_age"
                )


            model_df = brand_df[
                    brand_df["model"] == model
                ]


            age_model = (
                    model_df
                    .groupby("age")["rating"]
                    .mean()
                    .reset_index()
                )


            fig = px.line(
                    age_model,
                    x="age",
                    y="rating",
                    markers=True,
                    title=f"{model} - Age vs Rating"
                )


            fig.update_xaxes(
                    range=[
                        min_age,
                        max_age
                    ],
                    title="Mobile Age"
                )


            st.plotly_chart(
                    fig,
                    use_container_width=True
                )



            # -------- Age vs Price --------

        elif age_option == "Age vs Price":
            brand = st.selectbox(
                    "Select Brand",
                    sorted(filtered_df["brand"].unique()),
                    key="price_age_brand"
                )


            brand_df = filtered_df[
                    filtered_df["brand"] == brand
                ]


            model = st.selectbox(
                "Select Model",
                sorted(brand_df["model"].unique()),
                key="price_age_model"
            )


            model_df = brand_df[
                brand_df["model"] == model
            ]


            age_price = (
                model_df
                .groupby("age")["price"]
                .mean()
                .reset_index()
            )


            fig = px.line(
                age_price,
                x="age",
                y="price",
                markers=True,
                title=f"{model} - Age vs Price"
            )


            fig.update_xaxes(
                range=[
                    min_age,
                    max_age
                ],
                title="Mobile Age"
            )


            fig.update_yaxes(
                title="Average Price"
            )


            st.plotly_chart(
                fig,
                use_container_width=True
            )


        else:

            st.warning(
                "Age column not available. Add release_year or age column."
            )

# ==================================================
# ADVANCED ANALYSIS
# ==================================================

elif opt == "Advanced Analysis":

    st.title("🚀 Advanced Analysis")


    advanced_tabs = st.tabs(
        [
            "Reviews Over Time",
            "Feature Analysis",
            "Feature Heatmap",
            "Brand Radar",
            "Correlation"
        ]
    )


    # ================= Reviews Over Time =================

    with advanced_tabs[0]:

        st.subheader(
            "Rating Trend Over Time"
        )


        if "review_date" in filtered_df.columns:


            brand = st.selectbox(
                "Select Brand",
                sorted(filtered_df["brand"].unique()),
                key="trend_brand"
            )


            brand_df = filtered_df[
                filtered_df["brand"] == brand
            ]


            model = st.selectbox(
                "Select Model",
                sorted(brand_df["model"].unique()),
                key="trend_model"
            )


            temp = brand_df[
                brand_df["model"] == model
            ].copy()


            temp["review_date"] = pd.to_datetime(
                temp["review_date"]
            ).dt.date


            trend = (
                temp
                .groupby("review_date")["rating"]
                .mean()
                .reset_index()
            )


            fig = px.line(
                trend,
                x="review_date",
                y="rating",
                markers=True,
                title=f"{brand} {model} Rating Trend"
            )


            st.plotly_chart(
                fig,
                use_container_width=True
            )


        else:

            st.warning(
                "review_date column not available"
            )



    # ================= Feature Analysis =================

    with advanced_tabs[1]:

        st.subheader(
            "Feature Performance Analysis"
        )


        features = [
            "battery_life_rating",
            "camera_rating",
            "performance_rating",
            "design_rating",
            "display_rating"
        ]


        feature_data = (
            filtered_df
            .groupby("brand")[features]
            .mean()
            .reset_index()
            .melt(
                id_vars="brand",
                var_name="Feature",
                value_name="Rating"
            )
        )


        fig = px.bar(
            feature_data,
            x="brand",
            y="Rating",
            color="Feature",
            barmode="group"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Feature Heatmap =================

    with advanced_tabs[2]:

        st.subheader(
            "Feature Rating Heatmap"
        )


        features = [
            "battery_life_rating",
            "camera_rating",
            "performance_rating",
            "design_rating",
            "display_rating"
        ]


        heat = (
            filtered_df
            .groupby("brand")[features]
            .mean()
        )


        fig, ax = plt.subplots(
            figsize=(10,5)
        )


        sns.heatmap(
            heat,
            annot=True,
            cmap="YlGnBu",
            ax=ax
        )


        st.pyplot(fig)



    # ================= Brand Radar =================

    with advanced_tabs[3]:

        st.subheader(
            "Brand Feature Comparison"
        )


        brand = st.selectbox(
            "Select Brand",
            sorted(filtered_df["brand"].unique()),
            key="radar_brand"
        )


        brand_df = filtered_df[
            filtered_df["brand"] == brand
        ]


        model = st.selectbox(
            "Select Model",
            sorted(brand_df["model"].unique()),
            key="radar_model"
        )


        model_df = brand_df[
            brand_df["model"] == model
        ]


        features = [
            "battery_life_rating",
            "camera_rating",
            "performance_rating",
            "design_rating",
            "display_rating"
        ]


        avg = model_df[features].mean()


        radar = pd.DataFrame(
            {
                "Feature": avg.index,
                "Rating": avg.values
            }
        )


        fig = px.line_polar(
            radar,
            r="Rating",
            theta="Feature",
            line_close=True
        )


        fig.update_traces(
            fill="toself"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )



    # ================= Correlation =================

    with advanced_tabs[4]:

        st.subheader(
            "Feature Correlation"
        )


        corr = filtered_df[
            [
                "rating",
                "price",
                "battery_life_rating",
                "camera_rating",
                "performance_rating",
                "design_rating",
                "display_rating"
            ]
        ].corr()


        fig, ax = plt.subplots(
            figsize=(8,6)
        )


        sns.heatmap(
            corr,
            annot=True,
            cmap="coolwarm",
            ax=ax
        )


        st.pyplot(fig)



# ==================================================
# ABOUT
# ==================================================

elif opt == "About":


    st.title(
        "📱 About Project"
    )


    st.info(
        """
        The Global Mobile Review Dashboard is an interactive
        data analytics application built using Streamlit.

        It analyzes mobile reviews from different brands,
        countries, prices and feature ratings.
        """
    )


    col1, col2 = st.columns(2)


    with col1:

        st.subheader(
            "📊 Features"
        )

        st.markdown(
            """
            - Brand Comparison

            - Model Analysis

            - Country Review Analysis

            - Price Analysis

            - Rating Trends

            - Feature Performance

            - Heatmaps

            - Radar Charts

            - Correlation Analysis
            """
        )


    with col2:

        st.subheader(
            "🛠 Built Using"
        )

        st.markdown(
            """
            - Python

            - Pandas

            - Streamlit

            - Plotly

            - Matplotlib

            - Seaborn
            """
        )


    st.divider()


    c1, c2, c3, c4 = st.columns(4)


    c1.metric(
        "Total Reviews",
        len(df)
    )


    c2.metric(
        "Brands",
        df["brand"].nunique()
    )


    c3.metric(
        "Countries",
        df["country"].nunique()
    )


    c4.metric(
        "Models",
        df["model"].nunique()
    )


    st.success(
        "Developed as a Mobile Review Data Analysis Dashboard."
    )
