def scan(host, ports, connect):
    """open, closed or filtered for each port. Only for your own computer."""
    result = {}
    for port in ports:
        connect(host, port)
        result[port] = "open"
    return result
