class ResourceStringTokenizer:
    #============================================================#
    def __init__(self, separators):
        self.seps = separators
    #============================================================#
    @staticmethod
    def _find_unquoted(text, separator):
        #------------------------------------------------------------#
        # Find the separator while ignoring occurrences inside quoted strings.
        quote = None
        escaped = False
        i = 0
        #------------------------------------------------------------#
        while i <= len(text) - len(separator):
            char = text[i]
            #------------------------------------------------------------#
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif quote:
                if char == quote:
                    quote = None
            elif char in ("'", '"'):
                quote = char
            elif text.startswith(separator, i):
                return i
            #------------------------------------------------------------#
            i += 1
        #------------------------------------------------------------#
        return -1
    #============================================================#
    @classmethod
    def split_once(cls, text, separator):
        #------------------------------------------------------------#
        index = cls._find_unquoted(text, separator)
        if index < 0:
            return text, None
        return text[:index], text[index + len(separator):]
    #============================================================#
    def separate_parameters(self, resource_string:str):
        #------------------------------------------------------------#
        resource_string, parameter_string = self.split_once(resource_string, self.seps.parameters)
        if parameter_string is None:
            return resource_string, None, None
        #------------------------------------------------------------#
        normal, temporary = self.split_once(parameter_string, self.seps.temporary_parameters)
        return resource_string, normal, temporary
