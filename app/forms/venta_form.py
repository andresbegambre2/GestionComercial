from datetime import date

from flask_wtf import FlaskForm
from wtforms import DateField, DecimalField, FileField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, InputRequired, NumberRange, Optional


class VentaForm(FlaskForm):
    cliente_id = SelectField("Cliente", coerce=int, validators=[DataRequired()])
    fecha = DateField("Fecha de venta", default=date.today, format="%Y-%m-%d", validators=[DataRequired()])
    fecha_vencimiento = DateField("Fecha de vencimiento", format="%Y-%m-%d", validators=[Optional()])
    tipo_pago = SelectField("Forma de pago", choices=[("CONTADO", "Contado"), ("CREDITO", "Crédito")], validators=[DataRequired()])
    abono_inicial = DecimalField("Abono inicial", default=0, places=2, validators=[InputRequired(), NumberRange(min=0)])
    observaciones = TextAreaField("Observaciones", validators=[Optional()])
    submit = SubmitField("Registrar venta")

    def validate_fecha_vencimiento(self, field):
        if self.tipo_pago.data == "CREDITO" and not field.data:
            raise ValueError("La fecha de vencimiento es obligatoria para una venta a crédito.")
        if field.data and self.fecha.data and field.data < self.fecha.data:
            raise ValueError("La fecha de vencimiento no puede ser anterior a la venta.")


class PagoVentaForm(FlaskForm):
    fecha = DateField("Fecha de pago", default=date.today, format="%Y-%m-%d", validators=[DataRequired()])
    valor = DecimalField("Valor del abono", places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    observaciones = TextAreaField("Observaciones", validators=[Optional()])
    numero_recibo = StringField("Número de recibo físico", validators=[DataRequired()])
    archivo_recibo = FileField("Foto o PDF del recibo", validators=[Optional()])
    submit = SubmitField("Registrar abono")
