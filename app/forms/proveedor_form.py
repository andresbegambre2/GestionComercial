from flask_wtf import FlaskForm
from wtforms import BooleanField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class ProveedorForm(FlaskForm):

    nombre = StringField(
        "Nombre",
        validators=[
            DataRequired(),
            Length(max=150)
        ]
    )

    telefono = StringField(
        "Teléfono",
        validators=[
            Optional(),
            Length(max=30)
        ]
    )

    direccion = StringField(
        "Dirección",
        validators=[
            Optional(),
            Length(max=200)
        ]
    )

    municipio = StringField(
        "Municipio",
        validators=[
            Optional(),
            Length(max=100)
        ]
    )

    observaciones = TextAreaField(
        "Observaciones",
        validators=[Optional()]
    )

    activo = BooleanField(
        "Activo",
        default=True
    )

    submit = SubmitField("Guardar proveedor")
