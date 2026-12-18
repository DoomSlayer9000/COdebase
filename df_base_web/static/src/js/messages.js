openerp.df_base_web_messages = function(instance) {

	instance.web.ActionManager.include({
		ir_actions_client: function (action,on_close) {
			if(!action.keep_content){
		        this.content_stop();
		        this.dialog_stop();
			}
	        var ClientWidget = instance.web.client_actions.get_object(action.tag);
	        (this.client_widget = new ClientWidget(this, action.params)).appendTo(this);
	        if(action.keep_content){
	        	on_close();
	        }
	    }
	});
	
	instance.web.action_notify = function(element, action) {
		element.do_notify(action.title, action.text, action.sticky);
		return {appendTo:function(arg){},stop:function(){}};
	};
	instance.web.client_actions.add("action_notify", "instance.web.action_notify");

	instance.web.action_warn = function(element, action) {
		element.do_warn(action.title, action.text, action.sticky);
		return {appendTo:function(arg){},stop:function(){}};
	};
	instance.web.client_actions.add("action_warn", "instance.web.action_warn");
}