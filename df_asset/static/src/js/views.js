openerp.df_asset = function (openerp) {

    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;

    openerp.df_asset = openerp.df_asset || {};
	
	openerp.web.ListView.Groups.include({
		render_dataset: function (dataset) {
			var self = this,
				list = new openerp.web.ListView.List(this, {
					options: this.options,
					columns: this.columns,
					dataset: dataset,
					records: this.records
				});
			this.bind_child_events(list);

			var view = this.view,
			   limit = view.limit(),
				   d = new $.Deferred(),
				page = this.datagroup.openable ? this.page : view.page;

			var fields = _.pluck(_.select(this.columns, function(x) {return x.tag == "field"}), 'name');
			var options = { offset: page * limit, limit: limit, context: {bin_size: true} };
			//TODO xmo: investigate why we need to put the setTimeout
			$.async_when().then(function() {dataset.read_slice(fields, options).then(function (records) {
				// FIXME: ignominious hacks, parents (aka form view) should not send two ListView#reload_content concurrently
				if (self.records.length) {
					self.records.reset(null, {silent: true});
				}
				if (!self.datagroup.openable) {
					view.configure_pager(dataset);
				} else {
					if (dataset.size() == records.length) {
						// only one page
						self.$row.find('td.oe-group-pagination').empty();
					} else {
						var pages = Math.ceil(dataset.size() / limit);
						self.$row
							.find('.oe-pager-state')
								.text(_.str.sprintf(_t("%(page)d/%(page_count)d"), {
									page: page + 1,
									page_count: pages
								}))
							.end()
							.find('button[data-pager-action=previous]')
								.attr('disabled', page === 0)
							.end()
							.find('button[data-pager-action=next]')
								.attr('disabled', page === pages - 1);
					}
				}

				self.records.add(records, {silent: true});
				list.render();
				d.resolve(list);
				if(self.records.length > 0){
					var length = self.records.length;
					var ref_id = self.records.at(0).attributes['id'];
					var model = dataset.model;
					view.rpc({
						url: '/web/dataset/call',
						async: true
					}, {
						model: model,
						method: 'read',
						args: [ref_id, ['read_time_stamp']]
					}).then(function (result) {
                        if (result){
                            var last = {}

                            for(var idx = 0; idx < length; ++idx)
                                if (model.indexOf('account.asset.depreciation.line')==0 || model.indexOf('df.asset.planning.line.area')==0){
                                      if (self.records.length > 0) {
                                        last[model+','+self.records.at(idx).attributes['id']] = result['read_time_stamp'];
                                }
                                }
                                else{
                                    last[model+','+self.records.at(idx).attributes['id']] = result['read_time_stamp'];
                                }


                            var context = dataset.get_context(null);
                            _.extend(context, {'__last_update': last});
                            dataset.context = context;
                        }
					});
				}
			});});
			return d.promise();
		}

	});

    openerp.web.Sidebar = openerp.web.Sidebar.extend({


        on_item_action_clicked: function(item) {
            var self = this;
            self.widget_parent.sidebar_context().then(function (context) {
                var res_model=item.action.res_model
                var ids = self.widget_parent.get_selected_ids();
                if (res_model != 'df_asset.sub.ledger.reports'){
                    if (ids.length == 0) {
                        //TODO: make prettier warning?
                        $("<div />").text(_t("You must choose at least one record.")).dialog({
                            title: _t("Warning"),
                            modal: true
                        });
                        return false;
                    }
                }
                var additional_context = _.extend({
                    active_id: ids[0],
                    active_ids: ids,
                    active_model: self.widget_parent.dataset.model
                }, context);
                self.rpc("/web/action/load", {
                    action_id: item.action.id,
                    context: additional_context
                }, function(result) {
                    result.result.context = _.extend(result.result.context || {},
                        additional_context);
                    result.result.flags = result.result.flags || {};
                    result.result.flags.new_window = true;
                    self.do_action(result.result, function () {
                        // reload view
                        self.widget_parent.reload();
                    });
                });
            });
        }

    });
   
    //-END-
};
