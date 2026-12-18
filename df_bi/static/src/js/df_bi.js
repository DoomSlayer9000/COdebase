/**
 * @author Reinier Reisy Quevedo Batista
 */
openerp.df_bi = function(openerp) {

    _t = openerp.web._t;

    openerp.web.Sidebar = openerp.web.Sidebar.extend({

        add_default_sections: function() {
            
            this._super();
			if(this.widget_parent.model == 'df.bi.schema' && this.widget_parent.fields_view.type === "tree"){
				
				this.add_section(_t('Advanced'), 'advanced');
				this.add_items('advanced', [
	                {
	                    label: _t("Export full schema"),
	                    callback: this.on_sidebar_schema_export_view
	                },
					{
	                    label: _t("Import saved schema"),
	                    callback: this.on_sidebar_schema_import_view
	                },
	            ]);
           }
           /*else if(this.widget_parent.model == 'df.bi.etl.tool.jobs' && this.widget_parent.fields_view.type === "tree"){
				
				this.add_section(_t('Advanced'), 'advanced');
				this.add_items('advanced', [
	                {
	                    label: _t("Export full job"),
	                    callback: this.on_sidebar_job_export_view
	                },
					{
	                    label: _t("Import saved job"),
	                    callback: this.on_sidebar_job_import_view
	                },
	            ]);
           }*/
        },

        on_sidebar_schema_export_view: function() {
            var self = this,
            view = this.widget_parent;
			return new openerp.web.Model('df.bi.schema.data').get_func("record_objects")(view.get_selected_ids()).pipe(function(result){
				
				result['name'] = _t('Export full schema information');
				var action_manager = new openerp.web.ActionManager(this);
		        action_manager.do_action(result);
		  	});
			
        },
		
		on_sidebar_schema_import_view: function() {
			
			var self = this,
            view = this.widget_parent;
			var action_manager = new openerp.web.ActionManager(this);
	        action_manager.do_action({
	        	
	        	name : _t('Import saved schema information'), 
	            res_model : 'df.bi.import.schema',
	            views : [[false, 'form']],
	            type : 'ir.actions.act_window',
	            flags : {
	                search_view: false,
	                sidebar : false,
	                views_switcher : false,
	                action_buttons : false,
	                pager: false,
	                display_title : false,
	            },
	            target: 'new'
	            
	        });
            
        },
        on_sidebar_job_export_view: function() {
            var self = this,
            view = this.widget_parent;
			return new openerp.web.Model('df.bi.job.data').get_func("record_objects")(view.get_selected_ids()).pipe(function(result){
				
				result['name'] = _t('Export full dashboard information');
				var action_manager = new openerp.web.ActionManager(this);
		        action_manager.do_action(result);
		  	});
			
        },
		
		on_sidebar_job_import_view: function() {
			
			var self = this,
            view = this.widget_parent;
			var action_manager = new openerp.web.ActionManager(this);
	        action_manager.do_action({
	        	
	        	name : _t('Import saved dashboard information'), 
	            res_model : 'df.bi.import.dashboard',
	            views : [[false, 'form']],
	            type : 'ir.actions.act_window',
	            flags : {
	                search_view: false,
	                sidebar : false,
	                views_switcher : false,
	                action_buttons : false,
	                pager: false,
	                display_title : false,
	            },
	            target: 'new'
	            
	        });
            
        },

    });

}
