openerp.df_contract = function(openerp) {

	
	openerp.web.ListView.List = openerp.web.ListView.List
			.extend({
				render : function(record) {

					this._super.apply(this, arguments);

					function checkRender(recordId, hide) {
						var elem = $('tr[data-id='
								+ recordId
								+ '] th.oe-record-edit-link img.oe-record-edit-link-img');
						if (elem.length == 0) {
							setTimeout(function() {
								checkRender(recordId, hide);
							}, 1)
						} else {
							if (hide) {
								elem.hide();
							} else {
								elem.show();
							}

						}
					}

					function checkState(viewList) {

						if (viewList.dataset
								&& viewList.dataset.model == 'df.contract') {
							var records = viewList.records.records;
							for ( var i = 0; i < records.length; i++) {
								var state = records[i].attributes.state;
								var id = records[i].attributes.id;
                                console.debug(state)
								if (state != 'draft' && state != 'pending' && state != 'approval') {
								if (i==0)
								 {
								    $('.oe_vm_switch_form').hide();
								 }
								 
									checkRender(id, true);
								} else {
								    if (i==0)
								 {
								    $('.oe_vm_switch_form').show();
								 }
									checkRender(id, false);
								}
							}
						} else {
							setTimeout(function() {
								checkState(viewList);
							}, 1)
						}
					}

					checkState(this);
				}
			});

	openerp.web.PageView = openerp.web.PageView
			.extend({
				_df_contract_checkstate : function(datarecord) {
					if (datarecord.state != 'draft'
							&& datarecord.state != 'pending' && datarecord.state != 'approval') {
						$('.oe_form_button_edit').hide();
						$('.oe_vm_switch_form').hide();
						
					} else {
						$('.oe_form_button_edit').show();
						$('.oe_vm_switch_form').show();
					}
				},
				_df_contract_statewrapper : function() {
					var self = this;
					function checkState(view) {
						if (view.datarecord.id) {
							self._df_contract_checkstate(view.datarecord);
						} else {
							setTimeout(function() {
								checkState(view);
							}, 1);
						}
					}

					if (this.model == "df.contract") {
						checkState(this);
						$('.oe_form_button_duplicate').hide();
					} else {
						$('.oe_form_button_duplicate').show();
					}

				},
				do_show : function() {
					this._df_contract_statewrapper();
					this._super.apply(this, arguments);
				},
				on_record_loaded : function(record) {
					if (record) {
						this._df_contract_checkstate(record);
					}
					return this._super.apply(this,arguments);
				}
			});

}
