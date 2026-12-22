
import asyncio
import time
import csv
from pathlib import Path
from statistics import mean

from aioquic.asyncio import connect
from aioquic.quic.configuration import QuicConfiguration

NUMBER_OF_TESTS = 30
MESSAGE = b"QUIC AI Handover Network Experiment" * 30


async def run_experiment():

    configuration = QuicConfiguration(
        is_client=True,
        alpn_protocols=["echo"]
    )

    configuration.verify_mode = False

    latencies = []

    async with connect(
        "127.0.0.1",
        4433,
        configuration=configuration
    ) as protocol:

        reader, writer = await protocol.create_stream()

        for _ in range(NUMBER_OF_TESTS):

            start = time.perf_counter()

            writer.write(MESSAGE)
            await writer.drain()

            response = await reader.readexactly(len(MESSAGE))

            end = time.perf_counter()

            if response != MESSAGE:
                raise ValueError("Received incorrect response")

            latency = (end - start) * 1000
            latencies.append(latency)

        writer.close()

    average_latency = mean(latencies)

    total_bytes = len(MESSAGE) * NUMBER_OF_TESTS
    total_time = sum(latencies) / 1000
    throughput = (total_bytes * 8) / total_time / 1_000_000

    print("\n========== QUIC EXPERIMENT RESULTS ==========")
    print(f"Number of tests: {NUMBER_OF_TESTS}")
    print(f"Average round-trip latency: {average_latency:.4f} ms")
    print(f"Throughput: {throughput:.4f} Mbps")
    print("=============================================")

    project_folder = Path(__file__).resolve().parents[1]
    output_file = project_folder / "data" / "quic_results.csv"

    with open(output_file, "w", newline="") as file:

        writer_csv = csv.writer(file)

        writer_csv.writerow([
            "protocol",
            "tests",
            "average_latency_ms",
            "throughput_mbps"
        ])

        writer_csv.writerow([
            "QUIC",
            NUMBER_OF_TESTS,
            average_latency,
            throughput
        ])

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    asyncio.run(run_experiment())
