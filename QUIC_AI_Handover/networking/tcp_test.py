
import socket
import threading
import time
import csv
from pathlib import Path
from statistics import mean

HOST = "127.0.0.1"
NUMBER_OF_TESTS = 30
MESSAGE = b"QUIC AI Handover Network Experiment" * 30

def receive_exactly(connection, size):
    data = b""

    while len(data) < size:
        chunk = connection.recv(size - len(data))

        if not chunk:
            raise ConnectionError("Connection closed unexpectedly")

        data += chunk

    return data


def tcp_server(ready, port_holder):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, 0))
        server.listen(1)

        port_holder.append(server.getsockname()[1])
        ready.set()

        connection, address = server.accept()

        with connection:
            for _ in range(NUMBER_OF_TESTS):
                data = receive_exactly(connection, len(MESSAGE))
                connection.sendall(data)


def run_experiment():
    ready = threading.Event()
    port_holder = []

    server_thread = threading.Thread(
        target=tcp_server,
        args=(ready, port_holder)
    )

    server_thread.start()
    ready.wait()

    port = port_holder[0]
    latencies = []

    total_bytes = len(MESSAGE) * NUMBER_OF_TESTS

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, port))

        start_time = time.perf_counter()

        for _ in range(NUMBER_OF_TESTS):
            request_start = time.perf_counter()

            client.sendall(MESSAGE)
            receive_exactly(client, len(MESSAGE))

            request_end = time.perf_counter()

            latency_ms = (request_end - request_start) * 1000
            latencies.append(latency_ms)

        end_time = time.perf_counter()

    server_thread.join()

    total_time = end_time - start_time
    average_latency = mean(latencies)
    throughput = (total_bytes * 8) / total_time / 1_000_000

    print("\n========== TCP EXPERIMENT RESULTS ==========")
    print(f"Number of tests: {NUMBER_OF_TESTS}")
    print(f"Average round-trip latency: {average_latency:.4f} ms")
    print(f"Throughput: {throughput:.4f} Mbps")
    print(f"Total time: {total_time:.4f} seconds")
    print("============================================")

    project_folder = Path(__file__).resolve().parents[1]
    results_folder = project_folder / "data"
    results_folder.mkdir(exist_ok=True)

    output_file = results_folder / "tcp_results.csv"

    with open(output_file, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "protocol",
            "tests",
            "average_latency_ms",
            "throughput_mbps",
            "total_time_seconds"
        ])

        writer.writerow([
            "TCP",
            NUMBER_OF_TESTS,
            average_latency,
            throughput,
            total_time
        ])

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    run_experiment()
