openerp.df_security_extensions = function (instance) {
    openerp.df_security_extensions_core(instance);
	openerp.df_security_extensions_chrome(instance);
	openerp.df_security_extensions_views(instance);
	openerp.df_security_extensions_admin(instance);
};