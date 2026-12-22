
import streamlit as st
import pandas as pd
import joblib
import subprocess
import sys
import time

from pathlib import Path

# --------------------------------
# PROJECT PATHS
# --------------------------------

PROJECT = Path(__file__).resolve().parents[1]

DATA = PROJECT / "data"
RESULTS = PROJECT / "results"
MODELS = PROJECT / "machine_learning" / "saved_models"
NETWORKING = PROJECT / "networking"

KEY_FILE = NETWORKING / "key.pem"
CERT_FILE = NETWORKING / "cert.pem"

st.set_page_config(
    page_title="QUIC AI Handover",
    page_icon="🌐",
    layout="wide"
)

# --------------------------------
# LOAD DATA
# --------------------------------

@st.cache_data
def load_data():
    return pd.read_csv(DATA / "network_dataset.csv")


@st.cache_data
def load_model_results():
    return pd.read_csv(RESULTS / "model_comparison.csv")


df = load_data()
model_results = load_model_results()

# --------------------------------
# HEADER
# --------------------------------

st.title("🌐 QUIC AI Handover Dashboard")

st.markdown(
    "### Intelligent Network Monitoring and Handover Prediction"
)

st.markdown(
    "Comparing TCP and QUIC performance and using "
    "machine learning to classify network conditions."
)

st.divider()

# --------------------------------
# SIDEBAR
# --------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Network Monitoring",
        "TCP vs QUIC",
        "ML Model Comparison",
        "AI Handover Prediction"
    ]
)

st.sidebar.info(
    "Project: QUIC Connection Migration "
    "under Wi-Fi to Cellular Handover"
)

# --------------------------------
# PAGE 1: NETWORK MONITORING
# --------------------------------

if page == "Network Monitoring":

    st.header("Network Monitoring")

    st.write(
        "Run network experiments and view collected measurements."
    )

    col1, col2 = st.columns(2)

    # TCP EXPERIMENT

    with col1:

        st.subheader("🔵 TCP Experiment")

        st.write(
            "Run a TCP echo test and measure "
            "latency and throughput."
        )

        if st.button("Run TCP Experiment", use_container_width=True):

            try:
                with st.spinner("Running TCP experiment..."):

                    result = subprocess.run(
                        [
                            sys.executable,
                            str(NETWORKING / "tcp_test.py")
                        ],
                        cwd=PROJECT,
                        capture_output=True,
                        text=True,
                        timeout=60
                    )

                if result.returncode == 0:
                    st.success("TCP experiment completed!")
                    st.code(result.stdout)
                    st.cache_data.clear()
                    st.rerun()
                else:
                    st.error("TCP experiment failed.")
                    st.code(result.stderr)

            except Exception as error:
                st.error(f"TCP experiment error: {error}")

    # QUIC EXPERIMENT

    with col2:

        st.subheader("🟣 QUIC Experiment")

        st.write(
            "Run a QUIC echo test and measure "
            "latency and throughput."
        )

        if KEY_FILE.exists() and CERT_FILE.exists():

            if st.button("Run QUIC Experiment", use_container_width=True):

                server = None

                try:
                    with st.spinner(
                        "Starting QUIC server and running client..."
                    ):

                        server = subprocess.Popen(
                            [
                                sys.executable,
                                str(NETWORKING / "quic_server.py")
                            ],
                            cwd=PROJECT,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE,
                            text=True
                        )

                        time.sleep(1.5)

                        if server.poll() is not None:
                            error = server.stderr.read()
                            raise RuntimeError(error)

                        result = subprocess.run(
                            [
                                sys.executable,
                                str(NETWORKING / "quic_client.py")
                            ],
                            cwd=PROJECT,
                            capture_output=True,
                            text=True,
                            timeout=60
                        )

                        if result.returncode != 0:
                            raise RuntimeError(result.stderr)

                        st.success("QUIC experiment completed!")
                        st.code(result.stdout)

                        st.cache_data.clear()
                        st.rerun()

                except Exception as error:
                    st.error(f"QUIC experiment failed: {error}")

                finally:
                    if server is not None and server.poll() is None:
                        server.terminate()

                        try:
                            server.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            server.kill()

        else:

            st.info(
                "The QUIC experiment is available in the local "
                "project environment. The live experiment is "
                "disabled on this hosted dashboard because its "
                "private server key is not included."
            )

    st.divider()

    st.subheader("Generated Dataset")

    st.metric("Total Observations", len(df))

    st.dataframe(
        df.head(15),
        use_container_width=True
    )

    st.subheader("Network Status Distribution")

    distribution = df["network_status"].value_counts()

    st.bar_chart(distribution)

# --------------------------------
# PAGE 2: TCP VS QUIC
# --------------------------------

elif page == "TCP vs QUIC":

    st.header("TCP vs QUIC Performance Comparison")

    tcp_file = DATA / "tcp_results.csv"
    quic_file = DATA / "quic_results.csv"

    if tcp_file.exists() and quic_file.exists():

        tcp = pd.read_csv(tcp_file)
        quic = pd.read_csv(quic_file)

        comparison = pd.DataFrame([
            {
                "Protocol": "TCP",
                "Latency (ms)": tcp.iloc[0]["average_latency_ms"],
                "Throughput (Mbps)": tcp.iloc[0]["throughput_mbps"]
            },
            {
                "Protocol": "QUIC",
                "Latency (ms)": quic.iloc[0]["average_latency_ms"],
                "Throughput (Mbps)": quic.iloc[0]["throughput_mbps"]
            }
        ])

        st.dataframe(
            comparison.round(4),
            use_container_width=True,
            hide_index=True
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Average Latency")
            st.bar_chart(
                comparison.set_index("Protocol")[["Latency (ms)"]]
            )

        with col2:
            st.subheader("Throughput")
            st.bar_chart(
                comparison.set_index("Protocol")[["Throughput (Mbps)"]]
            )

        st.info(
            "These are local baseline measurements. "
            "They are not measurements from an actual "
            "Wi-Fi-to-cellular handover."
        )

    else:
        st.warning("Run both network experiments to compare their results.")

# --------------------------------
# PAGE 3: ML MODEL COMPARISON
# --------------------------------

elif page == "ML Model Comparison":

    st.header("Machine Learning Model Evaluation")

    st.write(
        "Comparing Decision Tree and Random Forest "
        "using the generated synthetic dataset."
    )

    st.dataframe(
        model_results.style.format({
            "Accuracy": "{:.2%}",
            "Precision": "{:.2%}",
            "Recall": "{:.2%}",
            "F1 Score": "{:.2%}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Accuracy Comparison")

    st.bar_chart(
        model_results.set_index("Model")[["Accuracy"]]
    )

    st.subheader("Precision, Recall and F1-score")

    st.bar_chart(
        model_results.set_index("Model")[
            ["Precision", "Recall", "F1 Score"]
        ]
    )

    st.caption(
        "Evaluation uses a held-out split of synthetic observations. "
        "Perfect scores do not establish real-world prediction accuracy."
    )

# --------------------------------
# PAGE 4: AI HANDOVER PREDICTION
# --------------------------------

elif page == "AI Handover Prediction":

    st.header("AI-Assisted Handover Prediction")

    st.write(
        "Enter network measurements to predict "
        "the current network condition."
    )

    model_choice = st.selectbox(
        "Select Machine Learning Model",
        ["Decision Tree", "Random Forest"]
    )

    latency = st.number_input(
        "Latency (ms)",
        min_value=0.0,
        max_value=1000.0,
        value=20.0
    )

    packet_loss = st.number_input(
        "Packet Loss (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.1
    )

    jitter = st.number_input(
        "Jitter (ms)",
        min_value=0.0,
        max_value=500.0,
        value=2.0
    )

    throughput = st.number_input(
        "Throughput (Mbps)",
        min_value=0.0,
        max_value=1000.0,
        value=50.0
    )

    if st.button("Predict Network Condition", type="primary"):

        filename = (
            "decision_tree.pkl"
            if model_choice == "Decision Tree"
            else "random_forest.pkl"
        )

        model = joblib.load(MODELS / filename)

        input_data = pd.DataFrame([{
            "latency": latency,
            "packet_loss": packet_loss,
            "jitter": jitter,
            "throughput": throughput
        }])

        prediction = model.predict(input_data)[0]

        st.subheader("Prediction Result")

        if prediction == "Stable":
            st.success("Network Status: STABLE")
            st.write("No immediate handover recommendation.")

        elif prediction == "Degrading":
            st.warning("Network Status: DEGRADING")
            st.write(
                "Recommendation: Prepare for a possible "
                "QUIC connection migration if an alternative "
                "path is available."
            )

        else:
            st.error("Network Status: CRITICAL")
            st.write(
                "Recommendation: Consider initiating "
                "a handover to a better available network path."
            )

        st.caption(
            "This is an AI-assisted recommendation prototype. "
            "It does not automatically migrate a live connection."
        )

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "QUIC AI Handover Project | Academic Prototype"
)
