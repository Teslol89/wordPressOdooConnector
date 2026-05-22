odoo.define('woocommerce_lego.kanban', function (require) {
    "use strict";

    var KanbanController = require('web.KanbanController');
    var KanbanView = require('web.KanbanView');
    var viewRegistry = require('web.viewRegistry');

    var WooCommerceLegoKanbanController = KanbanController.extend({
        renderButtons: function ($node) {
            this._super.apply(this, arguments);
            // Aquí puedes añadir botones adicionales al controlador si es necesario
        },
        _onActionClick: function (ev) {
            ev.preventDefault();
            var $el = $(ev.currentTarget);
            var action = $el.data('name');
            var self = this;

            // Mostrar notificación al hacer clic en una acción
            this.do_notify(
                "Acción iniciada",
                "Se ha iniciado la acción: " + $el.text().trim(),
                false
            );

            // Ejecutar la acción del dropdown
            this._rpc({
                model: this.modelName,
                method: 'action_' + action.split('.').pop(),
                args: [this.initialState.context.active_id],
                context: this.initialState.context,
            }).then(function (result) {
                self.do_action(result);
            });
        },
    });

    var WooCommerceLegoKanbanView = KanbanView.extend({
        config: _.extend({}, KanbanView.prototype.config, {
            Controller: WooCommerceLegoKanbanController,
        }),
    });

    viewRegistry.add('woocommerce_lego_kanban', WooCommerceLegoKanbanView);

    return {
        WooCommerceLegoKanbanController: WooCommerceLegoKanbanController,
        WooCommerceLegoKanbanView: WooCommerceLegoKanbanView,
    };
});