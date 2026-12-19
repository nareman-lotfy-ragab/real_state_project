from odoo import fields, models, api


class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade', domain= "[('state', '=', 'active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one('payment.method', string='Payment Method',)

    # @api.model
    # def create(self, vals):
    #     """Override create to generate lease payment reference"""
    #     if vals.get('name', 'New') == 'New':
    #         vals['name'] = self.env['ir.sequence'].next_by_code('lease.payment') or 'New'
    #     return super(LeasePayment, self).create(vals)



    # @api.model_create_multi
    # def create(self, vals_list):
    #     for vals in vals_list:
    #         if vals.get('reference', 'New') == 'New':
    #             vals['reference'] = self.env['ir.sequence'].next_by_code(
    #                 'maintenance.sequence'
    #             ) or 'New'

    #     return super().create(vals_list)