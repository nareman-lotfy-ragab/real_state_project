
from odoo import models, fields, api
from odoo.exceptions import UserError


class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Lease Reference', required=True)
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent')
    deposit_paid = fields.Float(string='Deposit Paid')
    description = fields.Text(string='Description')
    notes = fields.Text(string='Notes')
    today = fields.Date(string='Today', default=fields.Date.today())
    created_by = fields.Many2one('res.users',string='Created By', default=lambda self: self.env.user, readonly=True,)
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration', store=True)
    CurruntlyActive = fields.Boolean(string='Currently Active', compute='_compute_currently_active')
    total_payment= fields.Float(string='Total Payment', compute='_compute_total_payment', store=True)
    payment_ids = fields.One2many('lease.payment', 'lease_id', string='Payments')
    lease_request_ids = fields.One2many('maintenance.request', 'lease_id', string='Maintenance Requests')

    next_payment_date = fields.Date(string='Last Reminder Sent')
    last_reminder_sent = fields.Date(string='Last Reminder Sent', readonly=True)



    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)


    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        # if vals.get('name', 'New') == 'New':
        
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
        property_id = self.env['real_estate.property'].browse(vals.get('property_id'))
        vals['monthly_rent'] = property_id.price
        if self.env.user.has_group('real_estate.group_tenant_manager'):
             vals['deposit_paid'] = property_id.price * 0.2
        elif self.env.user.has_group('real_estate.group_tenant'):
             vals['deposit_paid'] = property_id.price * 0.1
        # # for record in self:
        # #                  record.write({'available': True})
        # elif self 
        # vals['start_date'] = fields.Date.today()
        # vals['deposit_paid'] = property_id.price * 0.1
        
        property= self.env['real_estate.property'].browse(vals.get('property_id'))
        tenant= self.env['real_estate.tenant'].browse(vals.get('tenant_id'))

        vals['notes'] = (
        f"Property: {property.name}\n"
        f"Property Price: {property.price}\n"
        f"Tenant: {tenant.name}"
    )

    
        return super(Lease, self).create(vals)


    can_set_draft = fields.Boolean(compute='_compute_button_visibility')
    can_set_active = fields.Boolean(compute='_compute_button_visibility')
    can_set_at_risk = fields.Boolean(compute='_compute_button_visibility')
    can_set_expired = fields.Boolean(compute='_compute_button_visibility')
    can_set_cancelled = fields.Boolean(compute='_compute_button_visibility')

    @api.depends('state')
    def _compute_button_visibility(self):
        for record in self:
            record.can_set_draft = record.state != 'draft'
            record.can_set_active = record.state != 'active'
            record.can_set_at_risk = record.state != 'at_risk'
            record.can_set_expired = record.state != 'expired'
            record.can_set_cancelled = record.state != 'cancelled'

    def action_set_draft(self):
        """Set the lease state to draft"""
        for record in self:
            record.state = 'draft'

    def action_set_active(self):
        """Set the lease state to active"""
        for record in self:
            record.state = 'active'

    def action_set_at_risk(self):
        """Set the lease state to at risk"""
        for record in self:
            record.state = 'at_risk'

    def action_set_expired(self):
        """Set the lease state to expired"""
        for record in self:
            record.state = 'expired'

    def action_set_cancelled(self):
        """Set the lease state to cancelled"""
        for record in self:
            record.state = 'cancelled'

    def action_get_tenant_name(self):
        """Get the tenant name and set it in the notes field"""
        for record in self:
            record.notes = record.tenant_id.name




    @api.depends('payment_ids.amount' )
    def _compute_total_payment(self):
        """Calculate total payment made for the lease"""
        for record in self:
            total_payment = sum(payment.amount for payment in record.payment_ids)
            record.total_payment = total_payment
   

    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0

    @api.depends('start_date', 'end_date', 'state')
    def _compute_currently_active(self):
        """check if the lease is currently active """
        today = fields.Date.today()
        for record in self:
            # if record.state == 'active' and record.start_date <= today <= record.end_date:
            #     record.CurruntlyActive = True
            # else:
            #     record.CurruntlyActive = False
            record.CurruntlyActive = False


    def send_reminder_email(self):
        template_xml_id = 'real_estate.email_template_payment_upcoming'
        if not template_xml_id:
            return
            
        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
            template.send_mail(lease.id, force_send=True)
            lease.last_reminder_sent = fields.Date.today()



    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([
            ('end_date', '<', today),
        ])
        for lease in expired_leases:
            lease.write({'state': 'expired'})

    