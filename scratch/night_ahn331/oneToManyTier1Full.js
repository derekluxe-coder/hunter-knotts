var globalRows;
var kit_validated = true;


function buildTableRow(tableBody, tableRow, row, rowNumber, number, kitNum) {
    let rgb = getGradient(row['days']);

    // cell 0
    buildCellCheckbox(tableRow, 'cb' + number, row['kit_num_ext']);
    // cell 1
    tableRow.append($('<td/>', {text: rowNumber}));
    // cell 2
    buildCellKitNumber(tableRow, 'OneToManyTier1Full.php', row['kit_num_ext'], row['color']);
    // cell 3
    buildCellName(tableRow, row['days'], row['name']);
    // cell 4
    buildCellEmail(tableRow, row['email'], row['kit_num_ext']);
    // cell 5
    buildCellNotes(tableRow, row['kit_num_ext'], row['name'], row['email']);
    // cell 6
    buildCellGedWikiTree(
        tableRow, row['id_family'], row['name'],
        row['WikiTreeID'], row['WikiTreeAccess'],
        row['kit_num_ext'], row['WikiTreeNameID']);
    // cell 7
    tableRow.append($('<td/>', {text: row['sex']}));
    // cell 8
    tableRow.append($('<td/>').append($('<div>', {class: 'shared_cm', text: row['shared_cm']})));
    // cell 9
    buildCellAutoLargestTier1(tableRow, user_ID, kitNum, row['kit_num_ext'], row['largest']);
    // cell 10
    tableRow.append($('<td/>', {text: Number(row['gen']).toFixed(2)}));
    // cell 11
    tableRow.append($('<td/>', {text: row['x_shared_cm']}));
    // cell 12
    buildCellDnaLargest(tableRow, user_ID, kitNum, row['kit_num_ext'], row['x_largest']);
    // cell 13
    buildCellOverlapICWTool(tableRow, kitNum, row['kit_num_ext']);
    // cell 14
    tableRow.append($('<td/>', {text: row['source']}));
    // cell 15
    buildCellOverlap(tableRow, row['overlap']);
    // cell 16
    buildCellAge(tableRow, row['days'], rgb);
    // cell 17
    buildCellMT(tableRow, row['MT_haplo'], row['mitoY_MT_id']);
    // cell 18
    buildCellY(tableRow, row['Y_haplo'], row['mitoY_Y_id']);

    tableBody.append(tableRow);

    tableRow.find('.shared_cm').on('click', function() { openProbOverlay(row['shared_cm']); });
}

$(document).ready(function () {
    var offset
    $("#select-all").on("click", function(){
        var element = document.getElementById("select-all");
        if ($("#select-all").hasClass('active')) {
            $("#otm-list input:checkbox").prop('checked', false);
            element.classList.remove('active');
        } else {
            $("#otm-list input:checkbox").prop('checked', true);
            element.classList.add('active');
        }
    });

    $("#select-all-gedcoms").on("click", function(){
        rows = globalRows;
        first = true;
        var newValue;
        for (var i in rows){
            row = rows[i];
            haveGED = row['id_family'] != "0";
            if (haveGED){
                checkbox = document.getElementById("cb"+i);
                if(first){
                    first = false;
                    newValue = !checkbox.checked;
                }
                checkbox.checked = newValue;
            }
        }
    });

    $("#otm-list").submit(function(form) {
        baseKit = $.trim($('#kit_num').val());
        $('#otm-list').append("<input type='hidden' name='baseKit' value='"+baseKit+"' />");
        return true;
    });

    var rowsCount = 0;

    $("#rowcount").html("");
    $("#overlay").hide();

    $("#rowspan").tablesorter({
        theme: 'bootstrap',
        showProcessing: true,
        widgets: ['uitheme', 'zebra', 'filter'],
        headerTemplate : '{content} {icon}',
        debug: false,
        ignoreCase: true,
        widgetOptions : {
            filter_columnFilters : true,
        },
        sortList : [[19,1]],
        headers: {
            0: {sorter: false},
            1: {sorter: false},
            2: {sorter: false},
            3: {sorter: false},
            4: {sorter: false},
            5: {sorter: false},
            6: {sorter: true},
            7: {sorter: true},
            8: {sorter: true},
            9: {sorter: true},
            10: {sorter: true},
            11: {sorter: true},
            12: {sorter: true},
            13: {sorter: true},
            14: {sorter: true},
            15: {sorter: true},
            16: {sorter: true},
            17: {sorter: true},
            18: {sorter: true},
            19: {sorter: true},
        },
    }).bind('sortStart sortEnd filterStart filterEnd', function(e, filter) {
        if ( (e.type === 'sortEnd') || (e.type === 'filterEnd') ) {
            $("#overlay").hide();
            if (rowsCount > 0)
                $("#rowcount").html("matches " + (+offset + 1)  + ":" + (+offset + rowsCount));
            else
                $("#rowcount").html("matches 0:0");
        } else if ( (e.type === 'sortStart') || (e.type === 'filterStart') ) {
            $("#rowcount").html("");
            $("#overlay").show();
        }
    });

    $("#otm-search").click(function() {
        if (kit_validated) {
            var kit_num = $("#kit_num").val();
            var cm_limit = $("#cm_limit").val();
            offset = $("#offset").val();
            var limit = $("#limit").val();
            var sort = "gen";
            var group = $('input[name=group]:checked').val();
            var tag_group = $('input[name=tag_group]:checked').val();
            var overlapLimit = $("#overlapLimit").val();

            $("#rowcount").html("");
            $("#overlay").show();
            
            // JQuery AJAX request
            // Don't understand how rowsCount is computed changed from - 2 to -4
            $.post("Include/OneToManyAPI.php", { 'kit_num': kit_num, 'cm_limit': cm_limit, 'offset': offset, 'limit': limit, 'group': group, 'tag_group': tag_group, 'overlapLimit': overlapLimit, 'tool_name': 'one_to_many_full_version', 'calling_site': 'app' }, function(data) {
                // process returned data
                // data is json
                line = data['Head'];
                let tableBody = $("#rowspan tbody");
                tableBody.empty();
                
                for (var i in line) {
                    tableBody.append(
                        $('<tr/>').append($('<td/>', {colSpan: 16, text: line[i]}))
                    );
                }

                let rowNumber = 0;
                if (data['Status'] === "Success"){
                    tableBody.html("");

                    $("#name-and-email").html(" for " + data['Base Kit Name'] + ", " + data['Base Kit Email']);
                    rows = data['Data'];
                    globalRows = rows;

                    for (var x in rows) {
                        rowNumber++;
                        let tableRow = $('<tr>');
                        let row = rows[x];
                        buildTableRow(tableBody, tableRow, row, rowNumber, x, kit_num);
                    }

                    line = data['Tail'];
                }

                if(line[0].startsWith("Tag")){
                    $("#statsRow td #statsText").text(line[0]);
                }
                rowsCount = rowNumber;
                $("#rowspan").trigger("update");
            }, "json")
                .fail(function(jqXHR, textStatus, error) {
                    alert( "AJAX error: " + error);
                })

            return false;
        } // Closing bracket for kit validation check
        else {
            return false;
        }
    });

    $('[data-toggle="tooltip"]').tooltip();

});
