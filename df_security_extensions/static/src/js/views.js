
openerp.df_security_extensions_views = function (openerp) {

    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;
	
	openerp.web.FormView.include({
		on_record_loaded: function(record) {
			var self = this;
			var res = this._super.apply(this, arguments);
			if(record != undefined && record.id != undefined){
				self.rpc({
					url: '/web/dataset/call',
					async: true
				}, {
					model: this.dataset.model,
					method: 'read',
					args: [record.id, ['read_time_stamp']]
				}).then(function (result) {
					var last = {}
					last[self.dataset.model+','+record.id] = result['read_time_stamp'];
					_.extend(self.dataset.context, {'__last_update': last});
				});
				
			}
			return res;
		}		
	});
	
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
						var last = {}
						for(var idx = 0; idx < length; ++idx)
							last[model+','+self.records.at(idx).attributes['id']] = result['read_time_stamp'];
						var context = dataset.get_context(null);
						_.extend(context, {'__last_update': last});
						dataset.context = context;
					});
				}
			});});
			return d.promise();
		}

	});
   
    //-END-
};
