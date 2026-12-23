OWN = ("127.0.0.1", "localhost")


def scan(host, ports, connect):
    """open, closed or filtered for each port. Only for your own computer."""
    if host not in OWN:
        raise PermissionError(f"Only your own computer may be scanned, not {host}.")
    for port in ports:
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError(f"Not a port: {port!r}")

    result = {}
    for port in ports:
        if port in result:
            continue
        try:
            connect(host, port)
            result[port] = "open"
        except ConnectionRefusedError:
            result[port] = "closed"
        except TimeoutError:
            result[port] = "filtered"
    return result
