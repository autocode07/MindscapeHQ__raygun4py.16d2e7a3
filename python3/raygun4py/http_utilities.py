

def build_wsgi_compliant_request(request):
    """TODO: Implement this function"""
    environ = {}
    
    # Standard CGI variables
    environ['REQUEST_METHOD'] = getattr(request, 'method', 'GET').upper()
    environ['PATH_INFO'] = getattr(request, 'path', '/')
    environ['QUERY_STRING'] = getattr(request, 'query_string', '')
    environ['CONTENT_TYPE'] = getattr(request, 'content_type', '')
    environ['CONTENT_LENGTH'] = str(getattr(request, 'content_length', 0))
    environ['SERVER_NAME'] = getattr(request, 'server_name', 'localhost')
    environ['SERVER_PORT'] = str(getattr(request, 'server_port', 80))
    environ['SERVER_PROTOCOL'] = getattr(request, 'server_protocol', 'HTTP/1.1')
    
    # Required WSGI variables
    environ['wsgi.version'] = (1, 0)
    environ['wsgi.url_scheme'] = getattr(request, 'scheme', 'http')
    environ['wsgi.input'] = getattr(request, 'body', None)
    environ['wsgi.errors'] = getattr(request, 'errors', None)
    environ['wsgi.multithread'] = True
    environ['wsgi.multiprocess'] = False
    environ['wsgi.run_once'] = False
    
    # Convert headers to HTTP_* format
    headers = getattr(request, 'headers', {})
    for header_name, header_value in headers.items():
        # Convert header name to HTTP_* format
        wsgi_key = 'HTTP_' + header_name.upper().replace('-', '_')
        environ[wsgi_key] = header_value
    
    return environ


def http_environ_var_to_header_key(key):
    "turns HTTP_REFERER like keys into Referer"
    parts = key.split('_')
    if parts[0] == "HTTP":
        parts.pop(0)

    return '-'.join([x.title() for x in parts])