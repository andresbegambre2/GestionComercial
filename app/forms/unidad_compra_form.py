from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import Length, Optional


class UnidadCompraForm(FlaskForm):

    numero_serie = StringField(
        "Número de serie",
        validators=[
            Optional(),
            Length(max=100)
        ]
    )

    submit = SubmitField("Registrar unidad")
