//  @@@ df_report_base custom JS @@@

//******************************************************************************************************************


openerp.df_report_base = function(openerp) {

    _t = openerp.web._t;
	

    openerp.web.Sidebar = openerp.web.Sidebar.extend({

        add_default_sections: function() {

			var self = this;
			var view = this.widget_parent;
           	//view_manager = view.widget_parent,
            //action = view_manager.action;
            if (this.session.uid === 1) {
                this.add_section(_t('Customize'), 'customize');
                this.add_items('customize', [{
                    label: _t("Translate"),
                    callback: view.on_sidebar_translate,
                    title: _t("Technical translation")
                }]);
            }

            this.add_section(_t('Other Options'), 'other');
            this.add_items('other', [
                {
                    label: _t("Import"),
                    callback: view.on_sidebar_import
                }, {
                    label: _t("Export"),
                    callback: view.on_sidebar_export
                },
            ]);
			
			
				
				var my_data = view.dataset;
				var resultcreate = true;
				var resultdelete = true;
				var resultwrite = true;

				self.rpc({
					url: '/web/dataset/call',
					async: false
				}, {
					model: 'ir.model.access',
					method: 'check',
					args: ['df.report.screen.config', 'create', false]
				}).then(function (result) {
					resultcreate = result;
				}); 

				self.rpc({
					url: '/web/dataset/call',
					async: false
				}, {
					model: 'ir.model.access',
					method: 'check',
					args: ['df.report.screen.config', 'unlink', false]
				}).then(function (result) {
					resultdelete = result;
				});   

				self.rpc({
					url: '/web/dataset/call',
					async: false
				}, {
					model: 'ir.model.access',
					method: 'check',
					args: ['df.report.screen.config', 'write', false]
				}).then(function (result) {
					resultwrite = result;
				});
			
				if (resultcreate && resultdelete && resultwrite)
				{
					this.add_section(_t('Advanced'), 'advanced');
					this.add_items('advanced', [
						{
							label: _t("Only selected elements"),
							callback: this.on_sidebar_pdf_export_selected
						},
						{
							label: _t("Only screen elements"),
							callback: this.on_sidebar_pdf_export_view
						},
						{
							label: _t("All filtered elements"),
							callback: this.on_sidebar_pdf_full_export_view
						},
						{
							label: _t("Set configuration for screen report"),
							callback: this.launching_wizard_config
						},

					] ); 
				};
			
			
        },
		
		
		on_sidebar_pdf_export_selected: function() {
            var self = this,
            view = this.widget_parent,
            columns = view.visible_columns;
			var my_data = view.dataset;
			var all_ids = [];
			
			if ((view.fields_view.type === "tree"))
			{

			
						all_ids = self.widget_parent.get_selected_ids();

				my_data.context.group_by = view.groups.datagroup.group_by;
				my_data.context = _.extend(my_data.context || my_data.context,{ current_model_description: view.name});
				
				$.blockUI();
				view.session.get_file({
					url: '/df_report_base/export/pdf_view',
					data: {data: JSON.stringify({
						model : view.model,
						ids : all_ids,
						action : view.widget_parent.action,
						domain : my_data.domain,
						context : my_data.context,
						view_type: view.fields_view.type,
						only_select: true,
						view_id: view.fields_view.view_id
					})},
				complete: $.unblockUI
				});
			
			}
			else
			{
			

							
				$('<div><h3>'+_t("Functionality only available in View of type tree")+'</h3><div>').dialog({
					dialogClass: "no-close",
					title: "Error",
					buttons: [{
						text: "OK",
						click: function() {$( this ).dialog( "close" );}
					}]
				});
			
			}
			
            
            
        },

        on_sidebar_pdf_export_view: function() {
            var self = this,
            view = this.widget_parent,
            columns = view.visible_columns;
			var my_data = view.dataset;
			var all_ids = [];
			
			if ((view.fields_view.type === "tree"))
			{
				$("tbody.ui-widget-content tr[data-id]").each(
					function(){
						all_ids.push(parseInt($(this).attr('data-id')));
					});
				my_data.context.group_by = view.groups.datagroup.group_by;
				my_data.context = _.extend(my_data.context || my_data.context,{ current_model_description: view.name});
				
				$.blockUI();
				view.session.get_file({
					url: '/df_report_base/export/pdf_view',
					data: {data: JSON.stringify({
						model : view.model,
						ids : all_ids,
						action : view.widget_parent.action,
						domain : my_data.domain,
						context : my_data.context,
						view_type: view.fields_view.type,
						view_id: view.fields_view.view_id
					})},
                complete: $.unblockUI
				});
			}
			else
			{
			

							
				$('<div><h3>'+_t("Functionality only available in View of type tree")+'</h3><div>').dialog({
					dialogClass: "no-close",
					title: "Error",
					buttons: [{
						text: "OK",
						click: function() {$( this ).dialog( "close" );}
					}]
				});
			
			}
   
        },
		
		on_sidebar_pdf_full_export_view: function() {
            var self = this,
            view = this.widget_parent,
            columns = view.visible_columns;
			var my_data = view.dataset;
			all_ids = [];
			
			if ((view.fields_view.type === "tree"))
			{
				my_data.context.group_by = view.groups.datagroup.group_by;
				my_data.context = _.extend(my_data.context || my_data.context,{ current_model_description: view.name});
				
				$.blockUI();
				view.session.get_file({
					url: '/df_report_base/export/pdf_full_view',
					data: {data: JSON.stringify({
						model : view.model,
						ids : [],
						action : view.widget_parent.action,
						domain : my_data.domain,
						context : my_data.context,
						view_type: view.fields_view.type,
						view_id: view.fields_view.view_id
					})},
                complete: $.unblockUI
				});
			}
			else
			{
			

							
				$('<div><h3>'+_t("Functionality only available in View of type tree")+'</h3><div>').dialog({
					dialogClass: "no-close",
					title: "Error",
					buttons: [{
						text: "OK",
						click: function() {$( this ).dialog( "close" );}
					}]
				});
			
			}
   
        },		
		
		launching_wizard_config: function() {
		
		var self = this,
        view = this.widget_parent,
        columns = view.visible_columns;
		var fields = [];
		var my_data = view.dataset;
		all_ids = [];
		var value_title = "",
		action_id = -1;
			
		
		if ((view.fields_view.type === "tree"))
		{
			
			
			for(i=0;i<columns.length;i++){
				fields.push(columns[i].id); 
			}
			
			$.when(new openerp.web.Model("df.action.manager").get_func("return_action_id")("df.wizard.screen.config").pipe(function (result) {
				action_id = result[0];
            }).then(function(){
			
					self.rpc("/web/action/load", { "action_id" : action_id }, function(result) {
					result.result.context = _.extend(result.result.context || my_data.context,
					{ view_id: view.fields_view.view_id, current_model: view.model, current_model_description: view.name,
					visible_fields: fields });
					result.result.flags = result.result.flags || {};
					result.result.flags.new_window = true;
					self.do_action(result.result, function () {
						// reload view
							self.widget_parent.reload();
						});
					});
				}));
		}
		else
		{
		

							
			$('<div><h3>'+_t("Functionality only available in View of type tree")+'</h3><div>').dialog({
				dialogClass: "no-close",
				title: "Error",
				buttons: [{
					text: "OK",
					click: function() {$( this ).dialog( "close" );}
				}]
			});
				
		}
		
        },

    });

}
