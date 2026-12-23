from ipaddress import ip_address, ip_network


def why_not(permission, address, when, action):
    """None if it is allowed. Otherwise the reason why it is not."""
    for network in permission["networks"]:
        if ip_address(address) in ip_network(network):
            return None
    return "not in the permission"
