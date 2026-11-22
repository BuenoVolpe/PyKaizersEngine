class ResourceReference:
    def __init__(self, resource_string: str, type: str, namespace: str, path: str,
                 context: str = "", string: str = None, extra=None,
                 parameters=None, temporary_parameters=None):
        self.type, self.namespace, self.context, self.path = type, namespace, context, path
        self.extra = list(extra or [])
        self.parameters = dict(parameters or {})
        self.temporary_parameters = dict(temporary_parameters or {})
        self.resource_string = resource_string
        self.string = string or resource_string
