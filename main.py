# main.py
import os
import socket
from flask import Flask, jsonify, request
from prometheus_client import Counter, generate_latest, CollectorRegistry, CONTENT_TYPE_LATEST, PROCESS_COLLECTOR, PLATFORM_COLLECTOR
from prometheus_client import make_wsgi_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from asgiref.wsgi import WsgiToAsgi

# Read environment variables (use defaults if not set)
APP_VERSION = os.getenv("APP_VERSION", "1.0")
APP_TITLE = os.getenv("APP_TITLE", "Devops for Cloud Assignment")

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNTER = Counter(
    "get_info_requests_total",
    "Total number of requests to /get_info endpoint",
    ['path', 'method']
)

# Flask endpoint
@app.route("/get_info", methods=["GET"])
def get_info():
    # increment counter with labels
    REQUEST_COUNTER.labels(path="/get_info", method=request.method).inc()

    # include hostname so you can see which pod served the request in Kubernetes
    hostname = socket.gethostname()
    return jsonify({
        "APP_VERSION": APP_VERSION,
        "APP_TITLE": APP_TITLE,
        "hostname": hostname
    })

# Expose /health
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

# Create a Prometheus WSGI app that exposes the default collectors (process, platform) + our custom metrics
# prometheus_client.make_wsgi_app serves a registry; default global registry is fine
metrics_app = make_wsgi_app()

# Mount metrics app under /metrics using DispatcherMiddleware
application = DispatcherMiddleware(app.wsgi_app, {
    '/metrics': metrics_app
})

# Convert to ASGI for uvicorn
asgi_app = WsgiToAsgi(application)

# For local debugging with ⁠ python main.py ⁠ (not required but handy)
if __name__ == "__main__":
    # Run Flask built-in for dev (not uvicorn) — useful if you prefer
    app.run(host="0.0.0.0", port=8000)
