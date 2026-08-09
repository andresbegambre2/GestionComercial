from flask_wtf import FlaskForm
from wtforms import DecimalField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class ProductoCompraForm(FlaskForm):
    codigo = StringField("Código", validators=[DataRequired(), Length(max=20)])
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=150)])
    descripcion = TextAreaField("Descripción", validators=[Optional()])
    categoria_id = SelectField("Categoría", coerce=int, validators=[DataRequired()])
    costo = DecimalField("Costo", places=2, validators=[DataRequired(), NumberRange(min=0)])
    precio_contado = DecimalField("Precio de contado", places=2, validators=[DataRequired(), NumberRange(min=0)])
    precio_credito = DecimalField("Precio de crédito", places=2, validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField("Crear y agregar producto")
