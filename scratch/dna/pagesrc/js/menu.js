
const freeToolsButton = document.getElementById('free-tools-button');
const freeToolsDropdown = document.getElementById('free-tools-dropdown');

const tierOneToolsButton = document.getElementById('tier-one-tools-button');
const tierOneToolsDropdown = document.getElementById('tier-one-tools-dropdown');

const genealogyToolsButton = document.getElementById('genealogy-tools-button');
const genealogyToolsDropdown = document.getElementById('genealogy-tools-dropdown');

const familyTreeToolsButton = document.getElementById('family-tree-tools-button');
const familyTreeToolsDropdown = document.getElementById('family-tree-tools-dropdown');

const profileButton = document.getElementById('profile-button');
const profileDropdown = document.getElementById('profile-dropdown');

freeToolsButton.addEventListener('click', () => {
    tierOneToolsDropdown.style.display = 'none';
    genealogyToolsDropdown.style.display = 'none';
    familyTreeToolsDropdown.style.display = 'none';
    profileDropdown.style.display = 'none';
});

tierOneToolsButton.addEventListener('click', () => {
    freeToolsDropdown.style.display = 'none';
    genealogyToolsDropdown.style.display = 'none';
    familyTreeToolsDropdown.style.display = 'none';
    profileDropdown.style.display = 'none';
});

genealogyToolsButton.addEventListener('click', () => {
    tierOneToolsDropdown.style.display = 'none';
    freeToolsDropdown.style.display = 'none';
    familyTreeToolsDropdown.style.display = 'none';
    profileDropdown.style.display = 'none';
});

familyTreeToolsButton.addEventListener('click', () => {
    freeToolsDropdown.style.display = 'none';
    tierOneToolsDropdown.style.display = 'none';
    genealogyToolsDropdown.style.display = 'none';
    profileDropdown.style.display = 'none';
});

profileButton.addEventListener('click', () => {
    freeToolsDropdown.style.display = 'none';
    tierOneToolsDropdown.style.display = 'none';
    familyTreeToolsDropdown.style.display = 'none';
    genealogyToolsDropdown.style.display = 'none';
});