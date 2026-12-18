openerp.df_document_distribution = function(openerp) {
	var session = openerp;
	var _t = openerp.web._t, _lt = openerp.web._lt;
	var QWeb = openerp.web.qweb;

	openerp.web.ListView.include( {
		do_add_record : function() {
			add_context = (_.extend({'active_model':this.dataset.model},this.dataset.context));
			if (this.dataset.model == 'mail.message') {
				return this.do_action( {
					res_model : 'mail.compose.message',
					// domain : [['type', '!=', 'object'], '|', ['name', '=',
					// this.dataset.model], ['name', 'ilike', this.dataset.model
					// + ',']],
					context: add_context,
					name: _t("Write"),
					views : [ [ false, 'form' ] ],
					type : 'ir.actions.act_window',
					view_type : "form",
					view_mode : "form",
					target : "new"
				});
			} else {
				this.select_record(null);
			}

		}
	});
}
