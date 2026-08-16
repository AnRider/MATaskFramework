# IMPORTS
# standard libraries 
from dataclasses import fields, asdict, is_dataclass
from enum import Enum
from typing import get_args, get_origin, get_type_hints

import json

class JsonSerializable:

    def to_json(self) -> str:
        return json.dumps(asdict(self))


    @classmethod
    def from_json(cls, data: str):
        return cls.from_dict(json.loads(data))

    @classmethod
    def from_dict(cls, data: dict):
        # TODO: support of derived clases using 'model_name'
        target_cls = cls._get_model_class(data)
        if target_cls is not cls:
            return target_cls.from_dict(data)

        type_hints = get_type_hints(cls)
        kwargs = {}

        for field in fields(cls):
            # El campo no existe en los datos
            if field.name not in data:
                continue

            value = data[field.name]
            field_type = type_hints.get(field.name)

            kwargs[field.name] = cls._from_dict_value(
                value,
                field_type
            )

        return cls(**kwargs)

    @classmethod
    def _get_model_class(cls, data: dict):
        # TODO: support of derived clases
        return cls

    @classmethod
    def _from_dict_value(cls, value, field_type):
        # Recursively deserialize nested and generic types

        # None
        if value is None:
            return None
        
        origin = get_origin(field_type)         # Base type (e.g., int or list)
        args = get_args(field_type)             # Arguments type  (e.g., element or key/value types)

        # Optional[T] → T
        # For Union types such as type | None, continue processing the actual type
        if type(None) in args:
            if len(args) == 2:
                field_type = args[0]
                origin = get_origin(field_type)
                args = get_args(field_type)
            else:
                # Other Union types are not supported and require specialized handling
                raise TypeError(f"Unsupported Union type: {field_type}")

        # list[T]
        if origin is list:
            element_type = args[0]

            return [
                cls._from_dict_value(item, element_type)
                for item in value
            ]

        # dict[K, V]
        if origin is dict:
            key_type, value_type = args
            return { key: cls._from_dict_value(item, value_type) for key, item in value.items() }

        # Other classes:
        if isinstance(field_type, type): 

            # Enum
            if issubclass(field_type, Enum):
                return field_type(value)

            # Dataclass
            if is_dataclass(field_type) and isinstance(value, dict):
                return field_type.from_dict(value)

        # Tipo simple
        return value