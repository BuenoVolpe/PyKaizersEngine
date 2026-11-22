def sort_objects(objects, key="order", reverse=False):
    #------------------------------------------------------------#
    def value(item):
        if isinstance(item, dict):
            return item.get(key, 9999)
        return getattr(item, key, 9999)
    #------------------------------------------------------------#
    return sorted(objects, key=value, reverse=reverse)
