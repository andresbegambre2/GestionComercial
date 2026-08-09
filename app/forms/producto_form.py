from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DecimalField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange


class ProductoForm(FlaskForm):

    codigo = StringField(
        "Código",
        validators=[
            DataRequired(),
            Length(max=20)
        ]
    )

    nombre = StringField(
        "Nombre",
        validators=[
            DataRequired(),
            Length(max=150)
        ]
    )

    descripcion = TextAreaField(
        "Descripción"
    )

    categoria_id = SelectField(
        "Categoría",
        coerce=int,
        validators=[
            DataRequired()
        ]
    )

    costo = DecimalField(
        "Costo",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    precio_contado = DecimalField(
        "Precio de contado",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    precio_credito = DecimalField(
        "Precio de crédito",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    activo = BooleanField(
        "Activo",
        default=True
    )

    submit = SubmitField(
        "Guardar producto"
    )