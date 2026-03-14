from flask import Flask, request, Response
from prometheus_client import Counter, Summary, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Metrics
REQUEST_COUNT = Counter(
    'app_requests_total',
    'Total number of requests',
    ['method', 'endpoint']
)

EXCEPTIONS = Counter(
    'app_exceptions_total',
    'Total number of unhandled exceptions',
    ['endpoint', 'exception_type']
)

PRINT_NUMBER = Summary(
    'app_print_number_summary',
    'Summarized information about numbers passed'
)

# Handle exceptions
@app.errorhandler(Exception)
def catch_all(e):
    EXCEPTIONS.labels(endpoint=request.path, exception_type=type(e).__name__).inc()
    return "Internal Server Error", 500


# Count requests
@app.before_request
def count_requests():
    REQUEST_COUNT.labels(method=request.method, endpoint=request.path).inc()


# Hello endpoint
@app.route('/hello')
def hello():
    return "Hello World"


# Print number endpoint
@app.route('/print_number')
def print_number():
    num_str = request.args.get('number', None)

    if num_str is None:
        return "Number needed", 400

    num = float(num_str)

    PRINT_NUMBER.observe(num)

    return f"Number: {num}"


# Endpoint to crash application
@app.route('/crash')
def crash():
    raise KeyError("Test Exception")


# Prometheus metrics endpoint
@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


# Run application
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)