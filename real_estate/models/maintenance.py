from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char()
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease', string='Lease' , domain="[('state', '=', 'active')]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    total_cost = fields.Float(
        string='Total Cost',
        compute='_compute_total_cost',
        store=True,
    )
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')

    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = rec.actual_cost * 1.3



    # def write(self, vals):
    #         if 'scheduled_date' in vals and vals['scheduled_date']:
    #             scheduled_date = fields.Date.to_date(vals['scheduled_date'])

    #             if scheduled_date < fields.Date.today():
    #                 raise ValidationError(
    #                     "Scheduled Date cannot be in the past!"
    #                 )

    #         return super(MaintenanceRequest, self).write(vals)

    

            

        
    def _cron_update_maintenance_state(self):
        """Scheduled action - update maintenance state based on scheduled date"""

        today = fields.Date.today()
        maintenance_requests = self.search([
            ('scheduled_date', '<', today)])
        for request in maintenance_requests:
            request.write({'state': 'done'})

        maintenance_request = self.search([
            ('scheduled_date', '=', False),
            
        ]) 

        for request in maintenance_request:
            request.write({'state': 'assigned', 'scheduled_date': today + timedelta(days=1)})


    
        # maintenance_requests = self.search([
        #     ('scheduled_date', '!=', False),
        #     ('state', 'not in', ['done', 'cancelled']),
        # ])

        # for request in maintenance_requests:
        #     if request.scheduled_date < today:
        #         request.write({'state': 'completed'})
        #     else:
        #         request.write({'state': 'in_progress'})