from engine.configs import configs
from engine.utils.dict_to_class import dict_to_class
from engine.resource_string.resource_reference import ResourceReference
from engine.resource_string.parser.validator import ResourceStringValidator
from engine.resource_string.parser.value import ResourceStringValueParser
from engine.resource_string.parser.tokenizer import ResourceStringTokenizer
from engine.resource_string.parser.parameters import ResourceStringParameters
from engine.resource_string.parser.structure import ResourceStringStructureParser

class ResourceStringParser:
    def __init__(self):
        self.seps = configs.engine.resource_strings_seps
        self.validator = ResourceStringValidator(self.seps)
        self.tokenizer = ResourceStringTokenizer(self.seps)
        self.value_parser = ResourceStringValueParser()
        self.parameters = ResourceStringParameters(self.seps)
        self.structure = ResourceStringStructureParser(self.seps)

    def parse(self, resource_string: str):
        if not self.validator.verify(resource_string):
            raise ValueError(f"Invalid resource string: {resource_string!r}")
        base, parameter_string, override_string = self.tokenizer.separate_parameters(resource_string)
        data = self.structure.parse(base)
        if not isinstance(data, dict) or not all(k in data for k in ("type", "namespace", "path")):
            raise ValueError(f"Malformed resource string: {resource_string!r}")
        context = dict_to_class(data)
        parameters = self.parameters.parse(parameter_string) or {}
        overrides = self.parameters.parse(override_string) or {}
        return ResourceReference(base, type=context.type, namespace=context.namespace,
            context=getattr(context, "context", ""), path=context.path,
            extra=getattr(context, "extra", []), parameters=parameters,
            string=getattr(context, "string", base), temporary_parameters=overrides)
