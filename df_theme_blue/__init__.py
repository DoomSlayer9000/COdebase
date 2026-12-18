import openerp
openerp.conf.server_wide_modules.append('df_theme_blue')

tpl = openerp.addons.web.controllers.main.html_template
tpl = tpl.replace('href="/web/static/src/img/favicon.ico"', 'href="/df_theme_blue/static/src/img/favicon.ico"')
openerp.addons.web.controllers.main.html_template = tpl