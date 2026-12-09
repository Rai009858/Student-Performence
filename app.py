import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set page layout to wide and dark-mode friendly
st.set_page_config(page_title="Student Performance Analytics", layout="wide")

# Title
st.title("🎓 Student Performance Analytics Dashboard")
st.markdown("An interactive analysis of student academic performance")

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv('cleaned_student_performance.csv')
    return df

df = load_data()
PASS_MARK = 10
correlation_cols = [
    'age', 'medu', 'fedu', 'traveltime',
    'studytime', 'failures', 'famrel',
    'freetime', 'goout', 'dalc', 'walc',
    'health', 'absences', 'g1', 'g2', 'g3'
]

# Sidebar Filters
st.sidebar.header("Dashboard Filters")

all_sex = sorted(df['sex'].dropna().unique())
selected_sex = st.sidebar.multiselect("Gender", options=all_sex, default=all_sex)

all_age = sorted(df['age'].dropna().unique())
selected_age = st.sidebar.multiselect("Age", options=all_age, default=all_age)

all_address = sorted(df['address'].dropna().unique())
selected_address = st.sidebar.multiselect("Address (Urban/Rural)", options=all_address, default=all_address)

all_study = sorted(df['studytime'].dropna().unique())
selected_study = st.sidebar.multiselect("Study Time (Levels 1-4)", options=all_study, default=all_study)

# Apply filters
filtered_df = df[
    df['sex'].isin(selected_sex) &
    df['age'].isin(selected_age) &
    df['address'].isin(selected_address) &
    df['studytime'].isin(selected_study)
]

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
else:
    # Key Performance Indicators (KPIs)
    total_students = len(filtered_df)
    avg_grade = filtered_df['g3'].mean()
    pass_rate = (filtered_df['g3'] >= PASS_MARK).mean() * 100
    failure_rate = 100 - pass_rate

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Students", f"{total_students:,}")
    col2.metric("Average Final Grade", f"{avg_grade:.2f} / 20")
    col3.metric("Pass Rate", f"{pass_rate:.1f}%")
    col4.metric("Failure Rate", f"{failure_rate:.1f}%")

    st.markdown("---")
    st.subheader("Academic Performance Analysis")

    # Distribution and Gender plots side-by-side
    c1, c2 = st.columns(2)

    with c1:
        fig1 = px.histogram(
            filtered_df,
            x='g3',
            color='sex',
            nbins=21,
            barmode='overlay',
            title='Final Grade Distribution',
            template='plotly_dark'
        )
        st.plotly_chart(fig1, use_container_width=True)

    with c2:
        gender_data = filtered_df.groupby('sex', as_index=False).agg(Average_Grade=('g3', 'mean'))
        fig2 = px.bar(
            gender_data,
            x='sex',
            y='Average_Grade',
            color='sex',
            title='Average Grade by Gender',
            text_auto='.2f',
            template='plotly_dark'
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Study performance & Absence analysis
    c3, c4 = st.columns(2)

    with c3:
        study_data = filtered_df.groupby('study_time_label', as_index=False).agg(Average_Grade=('g3', 'mean'))
        fig3 = px.bar(
            study_data,
            x='study_time_label',
            y='Average_Grade',
            color='Average_Grade',
            title='Study Time vs Final Grade',
            text_auto='.2f',
            template='plotly_dark'
        )
        st.plotly_chart(fig3, use_container_width=True)

    with c4:
        fig4 = px.scatter(
            filtered_df,
            x='absences',
            y='g3',
            color='result',
            hover_data=['sex', 'age', 'studytime'],
            title='Absences vs Final Grade',
            template='plotly_dark'
        )
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")
    st.subheader("Student & Family Dynamics")

    c5, c6 = st.columns(2)

    with c5:
        parent_data = filtered_df.groupby(['medu', 'fedu'], as_index=False)['g3'].mean()
        fig5 = px.density_heatmap(
            parent_data,
            x='medu',
            y='fedu',
            z='g3',
            histfunc='avg',
            text_auto='.1f',
            title='Parental Education vs Final Grade',
            color_continuous_scale='Viridis',
            template='plotly_dark'
        )
        st.plotly_chart(fig5, use_container_width=True)

    with c6:
        progression = pd.DataFrame({
            'Term': ['First Period (G1)', 'Second Period (G2)', 'Final Grade (G3)'],
            'Average Grade': [
                filtered_df['g1'].mean(),
                filtered_df['g2'].mean(),
                filtered_df['g3'].mean()
            ]
        })
        fig6 = px.line(
            progression,
            x='Term',
            y='Average Grade',
            markers=True,
            title='Academic Grade Progression',
            template='plotly_dark'
        )
        st.plotly_chart(fig6, use_container_width=True)

    st.markdown("---")
    st.subheader("Correlation & Dataset Explorer")

    corr = filtered_df[correlation_cols].corr()
    fig7 = px.imshow(
        corr,
        text_auto='.2f',
        color_continuous_scale='RdBu_r',
        color_continuous_midpoint=0,
        title='Student Performance Correlation Heatmap',
        template='plotly_dark'
    )
    st.plotly_chart(fig7, use_container_width=True)

    # Download Button & Interactive Data Frame Viewer
    csv_data = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data CSV",
        data=csv_data,
        file_name="student_performance_filtered.csv",
        mime="text/csv"
    )

    st.dataframe(filtered_df, use_container_width=True)
