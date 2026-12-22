
import asyncio
from aioquic.asyncio import serve
from aioquic.asyncio.protocol import QuicConnectionProtocol
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import StreamDataReceived


class EchoProtocol(QuicConnectionProtocol):

    def quic_event_received(self, event):

        if isinstance(event, StreamDataReceived):

            self._quic.send_stream_data(
                event.stream_id,
                event.data,
                end_stream=event.end_stream
            )

            self.transmit()


async def main():

    configuration = QuicConfiguration(
        is_client=False,
        alpn_protocols=["echo"]
    )

    configuration.load_cert_chain(
        certfile="networking/cert.pem",
        keyfile="networking/key.pem"
    )

    await serve(
        "127.0.0.1",
        4433,
        configuration=configuration,
        create_protocol=EchoProtocol
    )

    print("QUIC server running on 127.0.0.1:4433")

    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
