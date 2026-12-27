def bucket(flag_name, user_id):
    raise NotImplementedError


def is_on(flag, tenant, user_id):
    raise NotImplementedError


def variant(flags, tenant, user_id, default):
    raise NotImplementedError


def share_on(flag, tenant, user_ids):
    raise NotImplementedError
