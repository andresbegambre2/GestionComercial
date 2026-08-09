from datetime import date

from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Optional


class CompraForm(FlaskForm):

    proveedor_id = SelectField(
        "Proveedor",
        coerce=int,
        validators=[DataRequired()]
    )

    fecha = DateField(
        "Fecha de compra",
        default=date.today,
        format="%Y-%m-%d",
        validators=[DataRequired()]
    )

    observaciones = TextAreaField(
        "Observaciones",
        validators=[Optional()]
    )

    submit = SubmitField("Guardar compra")
