from odoo import http
from odoo.http import request


class TenantController(http.Controller):

    @http.route('/tenants', type='http', auth='public', website=True)
    def tenant_listing(self, **kw):
        """Main listing page - shows tenants with optional filters."""
        # Get filter parameters from URL query string
        tenant_name = kw.get('tenant_name')
        tenant_email = kw.get('tenant_email')
        tenant_phone = kw.get('tenant_phone')
        
        # Build search domain
        domain = []
        
        if tenant_name:
            domain.append(('name', 'ilike', tenant_name))
        if tenant_email:
            domain.append(('email', 'ilike', tenant_email))
        if tenant_phone:
            domain.append(('phone', 'ilike', tenant_phone))
        
        # Fetch tenants (sudo for public access)
        Tenant = request.env['real_estate.tenant'].sudo()
        tenants = Tenant.search(domain, order='id desc', limit=20)
        
        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
            'tenant_name': tenant_name,
            'tenant_email': tenant_email,
            'tenant_phone': tenant_phone,
        })