var UserKitSearch = {
    dropdowns: [],

    init: function (searchInputId, dropdownButtonId, dropdownListId) {
        var dropdown = {
            userKitSearchInputIdSelector: $('#' + searchInputId),
            userKitDropDownButtonSelector: $('#' + dropdownButtonId),
            userKitDropDownListSelector: $('#' + dropdownListId),
        };

        this.dropdowns.push(dropdown);

        this.toggleListListener(dropdown);
        this.selectItemListener(dropdown);
        this.filterListListener(dropdown);
        this.closeListListener(dropdown);
    },

    toggleListListener: function (dropdown) {
        var self = this;
        dropdown.userKitDropDownButtonSelector.on("click", function (event) {
            event.preventDefault();
            dropdown.userKitDropDownListSelector.toggle();
        });

        dropdown.userKitSearchInputIdSelector.on("click", function (event) {
            dropdown.userKitDropDownListSelector.toggle();
        });
    },

    selectItemListener: function (dropdown) {
        var self = this;
        dropdown.userKitDropDownListSelector.children().on("click", function (e) {
            dropdown.userKitSearchInputIdSelector.val($(e.currentTarget).attr('data-ref-number')).change();
            dropdown.userKitDropDownListSelector.hide();
        });
    },

    filterListListener: function (dropdown) {
        var self = this;
        dropdown.userKitSearchInputIdSelector.on("keyup", function () {
            var filterText = dropdown.userKitSearchInputIdSelector.val().toLowerCase();
            for (var item of dropdown.userKitDropDownListSelector.children()) {
                var itemSelector = $(item);
                if (itemSelector.text().toLowerCase().includes(filterText)) {
                    itemSelector.show();
                } else {
                    itemSelector.hide();
                }
            }

            if (dropdown.userKitSearchInputIdSelector.val()) {
                dropdown.userKitDropDownListSelector.show();
            } else {
                dropdown.userKitDropDownListSelector.hide();
            }
        });
    },

    closeListListener: function (dropdown) {
        var self = this;
        var componentSelector = $('.user-kit-search');
        $(document).mouseup(function (e) {
            if (!componentSelector.is(e.target) && componentSelector.has(e.target).length === 0) {
                dropdown.userKitDropDownListSelector.hide();
            }
        });
    },
};
