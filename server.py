import argparse
import http
import http.server
import os
import io
import tarfile
import shutil
import os.path
import typing

class Handler(http.server.SimpleHTTPRequestHandler):
    def list_directory(self, *_: typing.Any, **__: typing.Any) -> None:
        # send 404 instead of directory listing
        self.send_error(http.HTTPStatus.NOT_FOUND, "File not found")

    def do_PUT(self) -> None:
        # read binary content from request
        size = int(self.headers["Content-Length"])
        file_bytes = io.BytesIO(self.rfile.read(size))

        # open a tar file from bytes
        with tarfile.open(fileobj=file_bytes) as tar_file:
            # remove existing directory
            shutil.rmtree(self.directory)

            # extract tar content into the target directory
            tar_file.extractall(self.directory, filter="data")

        self.send_response(http.HTTPStatus.CREATED, "page updated")
        self.end_headers() # flush response

    def translate_path(self, path: str) -> str:
        sys_path = super().translate_path(path)
        # hide dotfiles
        if os.path.basename(sys_path).startswith("."):
            return ""
        return sys_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", default=os.getcwd())
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    # init server to listen to all interfaces
    server_address = ("0.0.0.0", args.port)
    server = http.server.ThreadingHTTPServer(
        server_address,
        # use built-in static files handler
        lambda *_: Handler(
            *_,
            directory=args.directory
        )
    )

    print(f"Serving HTTP on {server_address[0]} port {server_address[1]} ...")
    server.serve_forever()