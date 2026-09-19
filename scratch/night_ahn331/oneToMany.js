// Load the notes json here.
var notes = {};
var currentKitNotes;
var selectedCell;

$.post('../../Include/NotesAPI.php', { action: 'open' })
.done(function (response) {
    notes = JSON.parse(response);
})
.fail(function (error) {
    console.error('Error:', error);
    alert('Failed to open notes.');
});

function getGradient(value) {
    let r = ('00' + parseInt(128 + (128 * value / 30))
        .toString(16))
        .substr(-2, 2);

    return '#' + r + 'ff' + r;
}

function buildCellDisabledCheckbox(tableRow, value) {
    tableRow.append(
        $('<td/>').append(
            $('<input/>', {
                name: value,
                disabled: 'disabled',
                type: 'checkbox'
            })
        )
    );
}

function buildCellCheckbox(tableRow, id, value) {
    tableRow.append(
        $('<td/>').append(
            $('<input/>', {
                id: id,
                name: `target_kits[]`,
                type: 'checkbox',
                value: value
            })
        )
    );
}

function buildCellKitNumber(tableRow, scriptName, kitNumber, tagColor) {
    let link = $('<a/>', {
        href: `${scriptName}?kit_num=${kitNumber}`,
        text: kitNumber,
        target: '_blank'
    })
    let cell = $('<td/>').append(link);
    cell.css('background-color', '#' + tagColor);
    tableRow.append(cell);
}

function buildCellName(tableRow, days, value) {
    value = decodeHtmlEntities(value);
    let cell = $('<td/>', {text: value});
    tableRow.append(cell);
}

function decodeHtmlEntities(text) {
    const entities = {
        '&#039;': "'",
        '&quot;': '"',
        '&amp;': '&',
        '&lt;': '<',
        '&gt;': '>',
        '&nbsp;': ' ',
        // Add other HTML entities here as needed
    };

    return text.replace(/&#?[a-zA-Z0-9]+;/g, match => entities[match] || match);
}

function buildCellEmail(tableRow, email, kitNumExt) {
    let cell = $('<td/>');
    $('<a>', {
        href: `/user_lookup2.php?kit_num=${kitNumExt}`,
        target: "_blank",
        text: email,
    }).appendTo(cell);
    tableRow.append(cell);
}

function truncateTitle(title) {
    // Handle blank spaces
    if (title.length == 0 || title == "<br>") {
        return "Open";
    }
    return title.length > 17 ? title.slice(0, 17) + "..." : title;
}

function decodeHtmlEntities(text) {
    const parser = new DOMParser();
    const decoded = parser.parseFromString(text, "text/html").body.textContent;
    if (decoded.trim() === ""){
        return "Open";
    }
    return decoded;
}

// Adjust function and replace with notes icon.
function buildCellNotes(tableRow, kit_num, display_name, email) {
    let cell = $('<td/>');
    $('<a>', {
        text: notes.notes[kit_num] ? truncateTitle(decodeHtmlEntities(notes.notes[kit_num].title)) : 'Add',
        href: '#',
        click: function(e) {
            e.preventDefault();

            Notes.loadNotes();
            currentKitNotes = kit_num;
            selectedCell = $(this).closest('td'); // Find the closest <td> element;
            $('#noteNumber').html(kit_num + ", " + display_name + ", " + email);

            // // Populate the textarea with the fetched note for the given kitNum
            // // Update the content of the #notesContent element
            if (notes.notes[kit_num]) {
                $('#notesContent').html(notes.notes[kit_num].content);
                $('#noteTitle').html(notes.notes[kit_num].title);
                $('.notes-last-saved').show();
                $('#noteLastSaved').html(notes.notes[kit_num].last_saved);
            } else {
                $('#noteTitle').html("");
                $('#notesContent').html("");
                $('.notes-last-saved').hide();
            }

            // Show the modal
            Notes.openNote();
        }
    }).appendTo(cell);  

    // Set the cell color
    if (notes.notes[kit_num]) {
        cell.css('background-color', '#BDD7BD')
    }

    tableRow.append(cell);
}

function buildCellGedWikiTree(tableRow, idFamily, name, wikiTreeID, wikiTreeAccess, kitNum, WikiTreeNameID) {
    let haveGED = idFamily !== 0;
    let haveAlias = name.charAt(0) === '*';
    let haveWiki = wikiTreeID !== 0 &&
        (
            wikiTreeAccess === 1 &&
            !haveAlias ||
            wikiTreeAccess === 2
        );
    let cell = $('<td/>');
    if (haveGED || haveWiki) {
        if (haveGED) {
            $("<a>", {
                href: `OneToManyGED.php?kit_num=${kitNum}`,
                text: 'GED',
            }).appendTo(cell);
        }
        if (haveWiki) {
            $("<a>", {
                href: `https://www.wikitree.com/wiki/${encodeURIComponent(WikiTreeNameID)}#Ancestors`,
                text: ' Wiki',
                target: '_blank'
            }).appendTo(cell);
        }
    }
    tableRow.append(cell);
}

function buildCellAge(tableRow, value, rgb) {
    let cell = $('<td/>', {
        text: value
    });
    if (value < 30) {
        cell.css('background-color', rgb);
    }
    tableRow.append(cell);
}

function buildCellMT(tableRow, mtHaplo, mitoYMTid) {
    let cell = $('<td/>', {text: mtHaplo});
    if (mitoYMTid != null && mitoYMTid.length > 0) {
        cell.append([
            $('<br/>'),
            $('<div/>', {
                class: "mitoY_link"
            }).append(
                $('<a/>', {
                    href: `https://www.mitoydna.org/public/mtKit?MtyID=${mitoYMTid}`,
                    target: '_blank',
                    text: 'mitoYDNA '
                }).append(
                    $('<img/>', {
                        class: 'mitoY_icon',
                        src: '/images/mitoY_chain_icon.svg',
                        alt: 'mitoYDNA.org Kit Info'
                    })
                )
            )
        ]);
    }
    tableRow.append(cell);
}

function buildCellY(tableRow, yHaplo, mitoYYid) {
    let cell = $('<td/>', {text: yHaplo});
    if (mitoYYid != null && mitoYYid.length > 0) {
        cell.append([
            $('<br/>'),
            $('<div/>', {
                class: "mitoY_link"
            }).append(
                $('<a/>', {
                    href: `https://www.mitoydna.org/public/YKit?MtyID=${mitoYYid}`,
                    target: '_blank',
                    text: 'mitoYDNA '
                }).append(
                    $('<img/>', {
                        class: 'mitoY_icon',
                        src: '/images/mitoY_chain_icon.svg',
                        alt: 'mitoYDNA.org Kit Info'
                    })
                )
            )
        ]);
    }
    tableRow.append(cell);
}

function buildCellAutoLargest(tableRow, userId, kitNum, kitNumEext, largest) {
    let cell = $('<td/>');
    $('<a>', {
        href: `/v_compare1.php?u=${userId}&kit1=${kitNum}&kit2=${kitNumEext}`,
        target: "_blank",
        text: largest,
    }).appendTo(cell);
    tableRow.append(cell);
}

function buildCellAutoLargestTier1(tableRow, userId, kitNum, kitNumEext, largest) {
    let cell = $('<td/>');
    $('<a>', {
        href: `/v_compare1.php?u=${userId}&kit1=${kitNum}&kit2=${kitNumEext}`,
        target: "_blank",
        text: largest,
    }).appendTo(cell);

    $('<a>', {
        href: `/v_compare_q1.php?u=${userId}&kit1=${kitNum}&kit2=${kitNumEext}`,
        target: "_blank",
        text: '   Q',
    }).appendTo(cell);

    tableRow.append(cell);
}

function buildCellDnaLargest(tableRow, userId, kitNum, kitNumEext, xLargest) {
    let cell = $('<td/>');
    $('<a>', {
        href: `/vx_compare1.php?u=${userId}&kit1=${kitNum}&kit2=${kitNumEext}`,
        target: "_blank",
        text: xLargest,
    }).appendTo(cell);
    tableRow.append(cell);
}

function buildCellOverlap(tableRow, overlap) {
    let cell = $('<td/>');
    cell.html(overlap);
    if (overlap === 0) {
        cell.html('N/A');
    } else if (overlap > 90000) {
    } else if (overlap > 72000) {
        cell.css('background-color', '#FFEEEE');
    } else if (overlap > 56250) {
        cell.css('background-color', '#FFCCCC');
    } else if (overlap > 45000) {
        cell.css('background-color', '#FFAAAA');
    } else {
        cell.css('background-color', '#FF8888');
    }
    tableRow.append(cell);
}

function buildCellOverlapICWTool(tableRow, kitNum, kitNumExt) {
    tableRow.append($('<td/>').append($('<a/>', {
        href: `/people_match1.php?kit1=${kitNum}&kit2=${kitNumExt}`,
        target: "_blank",
        text: "Match",
    })));
}

function CheckKitAccess(kitNum) {
    kit_validated = false;

    if (kitNum) {
        data = new FormData();
        data.append('kit_num', kitNum);
        $.ajax({
            url: "/Include/CheckKitAjax.php",
            type: "POST",
            data: data,
            contentType: false,
            cache: false,
            processData: false,
            success: function (response) {
                if (response != 0) {
                    parsed_response = JSON.parse(response);
                    if (parsed_response.hasOwnProperty('success')) {

                        if (!parsed_response.hasOwnProperty('has_access')) {
                            AccessOverlay('You do not have permission to use the ' + kitNum + ' kit. Please check and make sure you are the owner or have been granted access to use this kit.', 'stay')
                        } 

                        if (parsed_response.hasOwnProperty('has_access')) {
                            kit_validated = true;
                        }

                    } else {
                        console.log("Error: " + parsed_response['error']);
                    }
                } else {
                    console.log("Error: No response returned from server.");
                }
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.log(errorThrown);
                console.log("Call to service failed");
                return false;
            }
        });
    }
}
