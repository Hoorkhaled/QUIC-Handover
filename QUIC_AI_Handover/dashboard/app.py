
import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT = Path(__file__).resolve().parents[1]

DATA = PROJECT / "data"
RESULTS = PROJECT / "results"
MODELS = PROJECT / "machine_learning" / "saved_models"

TCP_FILE = DATA / "tcp_results.csv"
QUIC_FILE = DATA / "quic_results.csv"
DATASET_FILE = DATA / "network_dataset.csv"
MODEL_RESULTS_FILE = RESULTS / "model_comparison.csv"

DT_MODEL = MODELS / "decision_tree.pkl"
RF_MODEL = MODELS / "random_forest.pkl"

FEATURES = ["latency", "packet_loss", "jitter", "throughput"]


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI-Based QUIC Handover",
    page_icon="🌐",
    layout="wide"
)

st.title("🌐 AI-Based QUIC Connection Migration")
st.caption("Network Monitoring | TCP vs QUIC | Machine Learning | AI Handover Prediction")

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a section:",
    [
        "Network Monitoring",
        "TCP vs QUIC Comparison",
        "ML Model Comparison",
        "AI Handover Prediction"
    ]
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def load_csv(file_path):
    if file_path.exists():
        try:
            return pd.read_csv(file_path)
        except Exception as error:
            st.error(f"Could not read {file_path.name}: {error}")
    return None


def show_saved_results(file_path, title):
    st.subheader(title)

    df = load_csv(file_path)

    if df is not None and not df.empty:
        st.dataframe(df, use_container_width=True)
        return df
    else:
        st.warning(f"No saved results found for {title}.")
        return None


def load_model(model_path):
    if model_path.exists():
        try:
            return joblib.load(model_path)
        except Exception as error:
            st.error(f"Could not load model: {error}")
    return None


# --------------------------------------------------
# 1. NETWORK MONITORING
# --------------------------------------------------

if page == "Network Monitoring":

    st.header("Network Monitoring")

    st.write(
        "This section displays the previously recorded TCP and QUIC "
        "experiment measurements."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("TCP Experiment")

        tcp_df = load_csv(TCP_FILE)

        if tcp_df is not None and not tcp_df.empty:
            st.success("TCP experiment results loaded.")
            st.dataframe(tcp_df, use_container_width=True)
        else:
            st.warning("TCP results are not available.")

    with col2:
        st.subheader("QUIC Experiment")

        quic_df = load_csv(QUIC_FILE)

        if quic_df is not None and not quic_df.empty:
            st.success("QUIC experiment results loaded.")
            st.dataframe(quic_df, use_container_width=True)
        else:
            st.warning("QUIC results are not available.")

    st.divider()

    st.subheader("About the QUIC Experiment")

    st.info(
        "The QUIC results shown here were collected from the previously "
        "executed QUIC client-server experiment and loaded from the saved CSV file. "
        "The hosted dashboard displays recorded results and does not start "
        "a new QUIC server or require the private server key."
    )


# --------------------------------------------------
# 2. TCP VS QUIC COMPARISON
# --------------------------------------------------

elif page == "TCP vs QUIC Comparison":

    st.header("TCP vs QUIC Performance Comparison")

    tcp_df = load_csv(TCP_FILE)
    quic_df = load_csv(QUIC_FILE)

    if (
        tcp_df is not None and not tcp_df.empty
        and quic_df is not None and not quic_df.empty
    ):

        st.subheader("TCP Results")
        st.dataframe(tcp_df, use_container_width=True)

        st.subheader("QUIC Results")
        st.dataframe(quic_df, use_container_width=True)

        st.subheader("Performance Charts")

        combined = pd.concat(
            [
                tcp_df.assign(Protocol="TCP"),
                quic_df.assign(Protocol="QUIC")
            ],
            ignore_index=True
        )

        numeric_columns = combined.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:
            selected_metric = st.selectbox(
                "Select a metric to compare:",
                numeric_columns
            )

            if "Protocol" in combined.columns:
                chart_data = combined[["Protocol", selected_metric]]

                st.bar_chart(
                    chart_data.groupby("Protocol").mean()
                )
        else:
            st.info("No numeric measurements are available for charting.")

    else:
        st.warning(
            "Both TCP and QUIC result files are required "
            "to display the comparison."
        )


# --------------------------------------------------
# 3. MACHINE LEARNING MODEL COMPARISON
# --------------------------------------------------

elif page == "ML Model Comparison":

    st.header("Machine Learning Model Comparison")

    st.write(
        "The project uses Decision Tree and Random Forest classifiers "
        "to classify network conditions."
    )

    metrics_df = load_csv(MODEL_RESULTS_FILE)

    if metrics_df is not None and not metrics_df.empty:

        st.subheader("Model Evaluation Results")
        st.dataframe(metrics_df, use_container_width=True)

        st.subheader("Model Performance")

        numeric_columns = metrics_df.select_dtypes(
            include="number"
        ).columns.tolist()

        if numeric_columns:
            st.bar_chart(
                metrics_df.set_index(metrics_df.columns[0])[numeric_columns]
            )

    else:
        st.warning("Model comparison results are not available.")

    st.divider()

    st.subheader("Training Dataset")

    dataset_df = load_csv(DATASET_FILE)

    if dataset_df is not None and not dataset_df.empty:

        st.write("Preview of the network dataset:")
        st.dataframe(dataset_df.head(20), use_container_width=True)

        if "network_status" in dataset_df.columns:
            st.write("Network Status Distribution")
            st.bar_chart(
                dataset_df["network_status"].value_counts()
            )

    else:
        st.warning("The network dataset was not found.")


# --------------------------------------------------
# 4. AI HANDOVER PREDICTION
# --------------------------------------------------

elif page == "AI Handover Prediction":

    st.header("AI-Based Network Handover Prediction")

    st.write(
        "Enter network measurements to predict the current network condition "
        "using the trained machine learning models."
    )

    decision_tree = load_model(DT_MODEL)
    random_forest = load_model(RF_MODEL)

    latency = st.number_input(
        "Latency (ms)",
        min_value=0.0,
        value=20.0,
        step=1.0
    )

    packet_loss = st.number_input(
        "Packet Loss (%)",
        min_value=0.0,
        value=0.1,
        step=0.1
    )

    jitter = st.number_input(
        "Jitter (ms)",
        min_value=0.0,
        value=2.0,
        step=0.5
    )

    throughput = st.number_input(
        "Throughput (Mbps)",
        min_value=0.0,
        value=50.0,
        step=1.0
    )

    if st.button("Predict Network Condition"):

        input_data = pd.DataFrame(
            [[latency, packet_loss, jitter, throughput]],
            columns=FEATURES
        )

        if decision_tree is not None:

            prediction = decision_tree.predict(input_data)[0]

            st.subheader("Decision Tree Prediction")
            st.success(f"Predicted Network Status: {prediction}")

        else:
            st.warning("Decision Tree model is not available.")

        if random_forest is not None:

            prediction = random_forest.predict(input_data)[0]

            st.subheader("Random Forest Prediction")
            st.success(f"Predicted Network Status: {prediction}")

        else:
            st.warning("Random Forest model is not available.")

        st.divider()

        st.subheader("AI Handover Recommendation")

        if latency >= 130 or packet_loss >= 3 or jitter >= 20 or throughput <= 10:
            st.error(
                "Critical network conditions detected. "
                "Handover to an alternative network is recommended if available."
            )

        elif latency >= 50 or packet_loss >= 0.5 or jitter >= 5 or throughput <= 30:
            st.warning(
                "Network degradation detected. "
                "Monitor the connection and prepare an alternative network."
            )

        else:
            st.success(
                "Network conditions are stable. "
                "Continue using the current connection."
            )

        st.caption(
            "The recommendation is based on the entered measurements. "
            "It does not automatically execute a real network migration."
        )
