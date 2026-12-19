from odoo import models, fields, api
from odoo.exceptions import UserError  # type: ignore[reportMissingImports]



class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string='Square Feet', digits=(10, 2))
    created_date = fields.Datetime(string='Created Date', default=fields.Datetime.now, readonly=True)
    agent_id = fields.Many2one('res.users', string='Agent')
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)
    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)
    # bathrooms=fields.Integer(string='Bathrooms', required=True)
    available_from=fields.Datetime()
    # deposit_required=fields.Float(string='Deposit Required', required=True)

    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')    
    
    monthly_revenue = fields.Float(
        string="Monthly Revenue",
        compute='_compute_monthly_revenue'
    )

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))
    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise UserError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})
            
    def mark_as_unavailable(self):
        """Mark property as unavailable"""
        for record in self:
            record.write({'available': False, 'description': record.name + ' marked as unavailable'})

    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])      
        for record  in self:
            record.write({'description': available_properties.mapped('name')})  


    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price' : False,
        })
        return super().copy(default)


    def action_view_leases(self):
            return {
                'type': 'ir.actions.act_window',
                'name': 'Leases',
                'res_model': 'real_estate.lease',
                'view_mode': 'tree,form',
                'domain': [('property_id', '=', self.id)],
                'target': 'current',
            }



    # def _cron_update_property_monthly_rent(self):
    #     """Cron job to update the monthly rent of properties every momth by 10%"""
    #     for property in self.search([]):
    #         property.monthly_rent *= 1.10




            
    def _cron_update_property_monthly_rent(self):
        """Cron job to increase property monthly rent by 10% every month"""

        properties = self.search([])

        for property in properties:
            property.price *= 1.10
            property.write({'price': property.price})