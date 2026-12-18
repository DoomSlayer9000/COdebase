openerp.df_database_code = function(openerp) {
	var QWeb = openerp.web.qweb,
    _t = openerp.web._t;
    openerp.web.Database.include({
    	init: function(parent, element_id, option_id) {
    		this._super(parent, element_id, option_id);
    		$.validator.addMethod('matches_code', function (s, _, re) {
	            return new RegExp(re).test(s);
	        }, _t("Invalid database code"));
    	}
    });
};