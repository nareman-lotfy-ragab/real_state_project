# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    'category': 'Uncategorized',
    'version': '0.1',
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm' , 'mail','website', 'portal' , 'base_automation'],

    # always loaded
    'data': [
    'security/security.xml',
    'security/ir.model.access.csv',
    'views/property_templates.xml',
    'views/tenant_templates.xml',
    'data/websiite_menu_data.xml',
    'data/mail_templete_data.xml',
    'data/lease_automation.xml',
    'views/views.xml',
    'views/templates.xml',
    'wizard/maintenance_wizerd.xml',
    'wizard/payment_wizerd.xml',
    'views/lease.xml',
    'views/tenant.xml',
    'views/property.xml',
    'views/portal_templates.xml',
    'views/payment_portal_templet.xml',
    'views/maintenance_portal_templates.xml',
    'views/payment.xml',
    'views/paymentMthods.xml',
    'views/Maintenance.xml',
    'views/menu.xml',
    'views/contacts.xml',
    'views/crm_custom.xml',
    'data/data.xml',
],
    'application': True,

    # only loaded in demonstration mode
    # 'demo': [
    #     'demo/demo.xml',
    # ],
}