class GenericClass:
    #============================================================#
    def __init__(self, data=None):
        self._data = {} if data is None else data
    #============================================================#
    def get(self, key, default=None):
        return getattr(self, key, default)
#============================================================#
def dict_to_class(data):
    #------------------------------------------------------------#
    if not isinstance(data, dict):
        return data
    #------------------------------------------------------------#
    obj = GenericClass({})
    for key, value in data.items():
        if isinstance(value, dict):
            value = dict_to_class(value)
        setattr(obj, key, value)
        obj._data[key] = value._data if isinstance(value, GenericClass) else value
    #------------------------------------------------------------#
    return obj
