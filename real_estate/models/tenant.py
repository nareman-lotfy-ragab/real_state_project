from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError
class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True , tracking=True)
    email = fields.Char(string='Email', required=True, index=True , tracking=True)
    phone = fields.Char(string='Phone Number', tracking=True)
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type')

    age = fields.Integer(string='Age', readonly=True)
    paid_amount = fields.Float(string='Paid Amount', compute='_compute_paid_amount', store=True)
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')
    user_id = fields.Many2one('res.users', string='Related User', index=True)

    def show_tenant_name(self):
        """Show tenant name in the log"""
        for record in self:
            if not self.env.user.has_group('real_estate.group_property_manager'):
                        raise UserError("Only Tenant Managers can mark Tenant as available.")
            for record in self:
                 record.write({'available': True})
            
    @api.model
    def create(self, vals):

        if (vals.get('email') or '').strip() == '':
            raise ValidationError("Email is required!")

        if vals.get('date_of_birth'):
            today = fields.Date.today()
            birth_date = fields.Date.to_date(vals['date_of_birth'])

            age = today.year - birth_date.year - (
                (today.month, today.day) < (birth_date.month, birth_date.day)
            )

            vals['age'] = age

        return super().create(vals)
            
    def write(self, vals):
        if vals.get('date_of_birth'):
            today = fields.Date.today()
            birth_date = fields.Date.to_date(vals['date_of_birth'])

            age = today.year - birth_date.year - (
                (today.month, today.day) < (birth_date.month, birth_date.day)
            )

            vals['age'] = age

        return super().write(vals)


    def copy(self, default=None):
        self.ensure_one()

        if self.property_type == 'villa':
            raise UserError("You cannot copy a tenant with villa property type!")

        default = dict(default or {})
        default['notes'] = 'not villa'

        return super().copy(default)


# taaaaaaaaaassssssssssskkkkkkkkkkkkk

    @api.onchange('property_type')
    def _onchange_property_type(self):
        if self.property_type:
            self.notes = f"Property type is {self.property_type}"
    
    @api.depends('lease_ids.monthly_rent', 'lease_ids.state')
    def _compute_paid_amount(self):
        for record in self:
            active_leases = record.lease_ids.filtered(
                lambda lease: lease.state == 'active'
            )

            record.paid_amount = sum(
                active_leases.mapped('monthly_rent')
            )


    #=============================

    def action_view_leases(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Leases',
            'res_model': 'real_estate.lease',
            'view_mode': 'tree,form',
            'domain': [('tenant_id', '=', self.id)],
            'target': 'current',
        }