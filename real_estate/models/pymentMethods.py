from odoo import fields, models
class PaymentMethod(models.Model):
    _name = 'payment.method'
    _description = 'Payment Method'

    name = fields.Char(string='Lease Reference', required=True)
    
