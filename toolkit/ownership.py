"""Direct UID relationship inspection, not a garbage collector."""


def index_objects(objects):
    index = {}
    for obj in objects:
        uid = obj["metadata"]["uid"]
        if not isinstance(uid, str) or not uid or uid in index:
            raise ValueError("missing, invalid, or duplicate UID")
        index[uid] = obj
    return index


def direct_dependents(index, owner_uid):
    if owner_uid not in index:
        raise KeyError(owner_uid)
    return sorted(uid for uid, obj in index.items()
                  if any(ref.get("uid") == owner_uid
                         for ref in obj["metadata"].get("ownerReferences", [])))
