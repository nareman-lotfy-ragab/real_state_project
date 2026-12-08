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