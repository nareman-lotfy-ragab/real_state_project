# from odoo import models, fields


# class PaymentWizard(models.TransientModel):
#     _name = 'payment.wizard'
#     _description = 'Payment Wizard'

#     lease_id = fields.Many2one(
#         'real_estate.lease',
#         required=True
#     )


#     amount = fields.Float(required=True)

#     payment_date = fields.Date(
#         default=fields.Date.today,
#         required=True
#     )

#     payment_method = fields.Selection([
#         ('cash', 'Cash'),
#         ('bank', 'Bank Transfer'),
#         ('check', 'Check'),
#     ], required=True, default='cash')


#     def action_confirm_payment(self):
#         self.ensure_one()

#         self.env['lease.payment'].create({
#             'lease_id': self.lease_id.id,
#             'amount': self.amount,
#             'payment_date': self.payment_date,
#             'payment_method': self.payment_method,
#         })

#         payment_request = self.env['payment.request'].create({
#             'property_id': self.property_id.id,
#             'lease_id': self.lease_id.id,
#             'amount': self.amount,
#             'payment_date': self.payment_date,
#             'payment_method': self.payment_method,
#         })

#         return {
#             'type': 'ir.actions.client',
#             'tag': 'display_notification',
#             'params': {
#                 'title': 'Request Submitted',
#                 'message': 'Your payment request has been submitted successfully and the manager has been notified.',
#                 'type': 'success',
#                 'sticky': False,
#                 'next': {'type': 'ir.actions.act_window_close'},
#             },
#         }



from odoo import models, fields


class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Payment Wizard'

    lease_id = fields.Many2one(
        'real_estate.lease',
        required=True
    )

    property_id = fields.Many2one(
        'real_estate.property',
        related='lease_id.property_id',
        readonly=True
    )

    amount = fields.Float(required=True)

    payment_date = fields.Date(
        default=fields.Date.today,
        required=True
    )

    due_date = fields.Date(
        string='Due Date',
        default=fields.Date.today,
        required=True
    )

    payment_method_id = fields.Many2one(
        'payment.method',
        string='Payment Method'
    )

    def action_confirm_payment(self):
        self.ensure_one()

        self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'amount': self.amount,
            'payment_date': self.payment_date,
            'due_date': self.due_date,
            'payment_method_id': self.payment_method_id.id,
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Payment Registered',
                'message': 'Payment registered successfully.',
                'type': 'success',
                'sticky': False,
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }