var notes = {};
var currentKitNotes;
var selectedCell = selectedCell || null;
var currentKitNotes = currentKitNotes || null;

const Notes = {
    modal: null,
    titleBox: null,
    content: null,
    status: null,
    saveLoading: null,
    deleteModal: null,
    textFormatButtons: null,
    notes: null,
    notesCellHomepage: null,

    init() {
        this.modal = document.getElementById('notesModal');
        this.titleBox = document.getElementById('noteTitle');
        this.content = document.getElementById('notesContent');
        this.status = document.getElementById('notesStatus');
        this.saveLoading = document.getElementById('notesSaveLoading');
        this.deleteModal = document.getElementById('notesDeleteModal');
        this.textFormatButtons = document.querySelectorAll('.notes-format-btn'),
        this.notes = this.loadNotes();
        this.notesCellHomepage = document.querySelectorAll('.open-notes-homepage'),
        this.setupEventListeners();
        if(this.notesCellHomepage !== null) {
            this.setupNotesHomepage();
        }

    },

    // Function to insert text at cursor position in a contenteditable div
    appendAtCursor(text) {
        let selection = window.getSelection();
        if (!selection.rangeCount) return;

        let range = selection.getRangeAt(0);
        range.deleteContents(); // Remove any selected text before inserting

        // Create a text node with the pasted text
        let textNode = document.createTextNode(text);
        range.insertNode(textNode);

        // Move the cursor after the inserted text
        range.setStartAfter(textNode);
        range.setEndAfter(textNode);
        selection.removeAllRanges();
        selection.addRange(range);
    },

    // Set up all necessary event listeners.
    setupEventListeners() {

        // Sanitize title box when pasting 
        this.titleBox.addEventListener('paste', (event) => {

            event.preventDefault(); // Prevent the default paste action

            let clipboardData = event.clipboardData || window.clipboardData;
            let textData = clipboardData.getData("text/plain");

            this.appendAtCursor(textData);

        });
        // Sanitize input to prevent attacks
        this.content.addEventListener("paste", function (event) {
            // Prevent the default paste behavior
            event.preventDefault();
          
            // Get the HTML content from the clipboard
            const clipboardData = event.clipboardData || window.clipboardData;
            const htmlData = clipboardData.getData("text/html");
            const textData = clipboardData.getData("text/plain");
          
            // Fallback to plain text if no HTML is available
            const rawContent = htmlData || textData;
          
            // Sanitize the content using DOMPurify
            const sanitizedContent = DOMPurify.sanitize(rawContent, {
              ALLOWED_TAGS: ['b', 'i', 'strong', 'em', 'u', 'ul', 'ol', 'li', 'p', 'br', 'span'],
              ALLOWED_ATTR: [] // Disallow all attributes
            });
          
            // Insert the sanitized content into the editable div
            const selection = window.getSelection();
            if (!selection.rangeCount) return;
          
            const range = selection.getRangeAt(0);
            range.deleteContents(); // Remove any selected text
          
            // Create a container for the sanitized content
            const tempContainer = document.createElement("div");
            tempContainer.innerHTML = sanitizedContent;
          
            // Create a DocumentFragment to insert all nodes at once
            const fragment = document.createDocumentFragment();
            Array.from(tempContainer.childNodes).forEach((node) => {
              fragment.appendChild(node);
            });
          
            // Insert the entire fragment at the current cursor position
            range.insertNode(fragment);
          
            // Move the cursor to the end of the inserted content
            range.collapse(false);
            selection.removeAllRanges();
            selection.addRange(range);
          });
          
    
        // Close note if Escape is pressed
        document.addEventListener('keydown', (event) => {
            if (event.key === 'Escape' && this.modal.style.display === 'block') {
                this.close();
            }

            if (this.modal.style.display === 'block') {
                if ((event.metaKey || event.ctrlKey) && event.key === 'b') {
                    const boldButton = document.getElementById('boldButton')
                    event.preventDefault(); // Prevent the default browser behavior
                    this.format('bold');
                    boldButton.classList.toggle('active');
                };
    
                if ((event.metaKey || event.ctrlKey) && event.key === 'i') {
                    const italicButton = document.getElementById('italicButton')
                    event.preventDefault(); // Prevent the default browser behavior
                    this.format('italic');
                    italicButton.classList.toggle('active');
                };
    
                if ((event.metaKey || event.ctrlKey) && event.key === 'u') {
                    const underlineButton = document.getElementById('underlineButton')
                    event.preventDefault(); // Prevent the default browser behavior
                    this.format('underline');
                    underlineButton.classList.toggle('active');
                };

                if ((event.metaKey || event.ctrlKey) && event.key === 'd') {
                    const strikethroughButton = document.getElementById('strikethroughButton')
                    event.preventDefault(); // Prevent the default browser behavior
                    this.format('strikethrough');
                    strikethroughButton.classList.toggle('active');
                };
            }
            
        });



        this.modal.addEventListener("modalShow", ()=> {
            this.toggleDeleteButton();
        });
        
        this.textFormatButtons.forEach(button => {
            button.addEventListener('mouseenter', () => {
              // Add hover class when mouse enters
              button.classList.add('hover');
            });
      
            button.addEventListener('mouseleave', (e) => {
              // Only remove hover class if the button wasn't clicked
              if (!button.hasAttribute('data-clicked')) {
                button.classList.remove('hover');
              }
            });
      
            button.addEventListener('click', () => {
              // Toggle the clicked state
              if (button.hasAttribute('data-clicked')) {
                button.removeAttribute('data-clicked');
                button.classList.toggle('active');
              } else {
                button.setAttribute('data-clicked', 'true');
                button.classList.toggle('active');
              }
            });
        });
    },  

    toggleDeleteButton() {
        notes = notes || {};
        const deleteBtn = document.querySelector('.notes-delete-btn');
        const hasContent = notes['notes'][currentKitNotes];
        deleteBtn.style.visibility = hasContent ? 'visible' : 'hidden';
    },

    updateLastEdited() {
        if ($('.notes-last-saved').css('display') === 'none') {
            $('.notes-last-saved').show();
          }
        $('#noteLastSaved').html(notes.notes[currentKitNotes].last_saved);
    },

    // Function to update the Notes cell if the user adds/deletes a note;
    updateNotesCell(action) {
        const currentColor = selectedCell.css('background-color');
        let neighborColor = selectedCell.next().css('background-color');
        if(action == 'save') {
            if(currentColor !== 'rgb(189, 215, 189)') { // If there is no notes, we set it green
                selectedCell.css('background-color', 'rgb(189, 215, 189)');
            }
            let decodedTitle = this.decodeHtmlEntities($('#noteTitle').html());
            let truncatedTitle = this.truncateTitle(decodedTitle);
            selectedCell.find('a').text(truncatedTitle);
        } else {
            // If there is no neighbor cell, set the current cell to white.
            if(!neighborColor) {
                neighborColor = 'rgb(255, 255, 255)';
            }
             // If there are notes, we set it to gray (odd or even)
            selectedCell.css('background-color', neighborColor);
            selectedCell.find('a').text('Add');
        }
    },

    delete() {
        this.deleteModal.style.display = 'flex';
    },

    cancelDelete() {
        this.deleteModal.style.display = 'none';
    },

    async confirmDelete() {
        try {
            notes = notes || {};

            // Ensure `currentKitNotes` index exists
            if (!notes['notes'][currentKitNotes]) {
                this.showStatus('Note deleted successfully!', 'success');
            } else {
                delete notes['notes'][currentKitNotes];

                var updatedNotes = JSON.stringify(notes['notes']);

                const response = await fetch('../../Include/NotesAPI.php', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: new URLSearchParams({
                        action: 'save',
                        new_notes: updatedNotes
                    })
                });
    
                if (!response.ok) {
                    throw new Error('Failed to delete note');
                }
                this.content.innerHTML = '';
                this.noteTitle('');
                this.updateNotesCell();

            }
            this.deleteModal.style.display = 'none';
            this.close();
        } catch (error) {
            this.showStatus('Error deleting note: ' + error.message, 'error');
        }
    },

    setNoteNumber(number) {
        document.getElementById('noteNumber').textContent = number;
    },

    noteTitle(newTitle) {
        const titleElement = document.getElementById('noteTitle');
        if (newTitle !== undefined) {
            titleElement.textContent = newTitle;
        }
        return titleElement.textContent;
    },

    async loadNotes() {
        $.post('../../Include/NotesAPI.php', { action: 'open' })
        .done(function (response) {
            notes = JSON.parse(response);
        })
        .fail(function (error) {
            console.error('Error:', error);
            alert('Failed to open notes. Please try again later.');
        });
        return notes;
    },

    async save() {

        this.saveLoading.style.display = 'inline';
        this.status.style.display = 'none';

        const content = $('#notesContent').html();
        const title = $('#noteTitle').html();
        notes = notes || {};

        // Ensure `currentKitNotes` index exists
        if (!notes['notes'][currentKitNotes]) {
            notes['notes'][currentKitNotes] = {}; // Initialize the key if it doesn't exist
        }

        // Get current time
        const now = new Date();

        // Get full date and time in UTC
        const current_UTC_time = now.toISOString().replace('T', ' ').split('.')[0];

        notes['notes'][currentKitNotes]['title'] = title;
        notes['notes'][currentKitNotes]['content'] = content;
        notes['notes'][currentKitNotes]['last_saved'] = current_UTC_time;
        
        var updatedNotes = JSON.stringify(notes['notes']);

        try {

            const response = await fetch('../../Include/NotesAPI.php', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: new URLSearchParams({
                    action: 'save',
                    new_notes: updatedNotes
                })
            });

            if (!response.ok) {
                throw new Error('Failed to save notes');
            }

            this.showStatus('Note Saved!', 'success');
        } catch (error) {
            this.showStatus('Error saving notes: ' + error.message, 'error');
        } finally {
            this.saveLoading.style.display = 'none';
        }

        this.updateLastEdited();
        this.updateNotesCell('save');
        this.toggleDeleteButton();

    },

    showStatus(message, type) {
        this.status.textContent = message;
        this.status.className = `notes-status ${type}`;
        this.status.style.display = 'block';

        // Clear any existing timeout
        if (this.statusTimeout) {
            clearTimeout(this.statusTimeout);
        }
        
        // Set new timeout to hide the status
        this.statusTimeout = setTimeout(() => {
            this.status.style.display = 'none';
            this.close();
        }, 1500); // Status will disappear and modal will close after 1.5 seconds
    },

    openNote() {
        this.modal.style.display = 'block';
        this.modal.dispatchEvent(new Event("modalShow"));
    },

    truncateTitle(title) {
        // Handle blank spaces
        if (title.length == 0 || title == "<br>") {
            return "Open";
        }
        return title.length > 17 ? title.slice(0, 17) + "..." : title;
    },

    decodeHtmlEntities(text) {
        const parser = new DOMParser();
        const decoded = parser.parseFromString(text, "text/html").body.textContent;
        if (decoded.trim() === ""){
            return "Open";
        }
        return decoded;
    },

    // Used in DNA Resource list in Home
    async setupNotesHomepage() {
        // const notes = await Notes.notes;
        this.notesCellHomepage.forEach(function(element) {
            let currentCell = $(element).closest('td'); // Find the closest <td> element;
            if(element.innerHTML != 'Add') {
                currentCell.css('background-color', '#BDD7BD');
            }
            element.addEventListener('click', (event) => {
                event.preventDefault();
                ref_num = element.getAttribute('data-kit');
                display_name = element.getAttribute('data-display-name');
                email = element.getAttribute('data-email');
                selectedCell = currentCell;
                currentKitNotes = ref_num;

                $('#noteNumber').html(ref_num + ", " + display_name + ", " + email);
                // load the notes modal with the appropriate data
                if (notes.notes[ref_num]) {
                    $('#notesContent').html(notes.notes[ref_num].content);
                    $('#noteTitle').html(notes.notes[ref_num].title);
                    $('.notes-last-saved').show();
                    $('#noteLastSaved').html(notes.notes[ref_num].last_saved);
                } else {
                    $('#noteTitle').html("");
                    $('#notesContent').html("");
                    $('.notes-last-saved').hide();
                }

                Notes.openNote();
            });
        });

    },

    close() {
        this.modal.style.display = 'none';
    },

    format(command) {
        document.execCommand(command, false, null);
        this.content.focus();
        this.updateActiveFormats();
    },

    // Update the updateActiveFormats function to include the new bullet format
    updateActiveFormats() {
        const formats = ['bold', 'italic', 'underline', 'strikethrough', 'insertUnorderedList'];
        formats.forEach(format => {
            const button = document.querySelector(`[data-format="${format}"]`);
            if (button) {
                if (document.queryCommandState(format)) {
                    button.classList.add('active');
                } else {
                    button.classList.remove('active');
                }
            }
        });
    }
};

document.addEventListener('DOMContentLoaded', () => {
    Notes.init();
});