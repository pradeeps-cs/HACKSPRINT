"""Loopback dashboard with a latest-frame cache independent of drive commands."""
import io
import json
import math
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image

frames = {}
types = {'/camera.jpg': 'image/jpeg', '/scan.json': 'application/json'}


def camera(msg):
    fmt = {'rgb8': 'RGB', 'bgr8': 'BGR', 'rgba8': 'RGBX',
           'bgra8': 'BGRX', 'mono8': 'L'}[msg.encoding.lower()]
    image = Image.frombytes('L' if fmt == 'L' else 'RGB',
                            (msg.width, msg.height), bytes(msg.data),
                            'raw', fmt, msg.step)
    output = io.BytesIO()
    image.save(output, 'JPEG', quality=83)
    return output.getvalue()


def scan(msg):
    ranges = [round(r, 3) if math.isfinite(r) and msg.range_min <= r <= msg.range_max
              else None for r in msg.ranges]
    return json.dumps(dict(start=msg.angle_min, step=msg.angle_increment,
                           limit=msg.range_max, ranges=ranges), allow_nan=False).encode()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(Path(__file__).with_name('web')))

    def do_GET(self):
        if self.path not in types:
            return super().do_GET()
        stamp, data = frames.get(self.path, (-math.inf, b''))
        if time.monotonic() - stamp > 1.5:
            data = b''
        self.send_response_only(200 if data else 204)
        self.send_header('Content-Type', types[self.path])
        self.send_header('Cache-Control', 'no-store')
        if data: self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if data:
            self.wfile.write(data)


def main():
    import rclpy
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image as RGB, LaserScan
    rclpy.init()
    node = rclpy.create_node('luna_dashboard')

    def subscribe(topic, kind, path, convert):
        def receive(msg):
            try:
                frames[path] = (time.monotonic(), convert(msg))
            except (ValueError, KeyError, OSError, TypeError) as error:
                node.get_logger().warning(f'{topic}: {error}', throttle_duration_sec=5)
        node.create_subscription(kind, topic, receive, qos_profile_sensor_data)

    subscribe('/luna/front/image_raw', RGB, '/camera.jpg', camera)
    subscribe('/scan', LaserScan, '/scan.json', scan)
    with ThreadingHTTPServer(('127.0.0.1', 8080), Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            rclpy.spin(node)
        finally:
            server.shutdown()
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()


if __name__ == '__main__':
    main()
