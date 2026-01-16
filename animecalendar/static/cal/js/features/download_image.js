function downloadImage(excludeIds = [], excludeClasses = []) {
    var node = document.body;

    // Default exclusions if not provided
    const defaultExcludeClasses = ['nav-links', 'messages'];
    const defaultExcludeIds = ['settingsModal'];

    const idsToExclude = excludeIds.length > 0 ? excludeIds : defaultExcludeIds;
    const classesToExclude = excludeClasses.length > 0 ? excludeClasses : defaultExcludeClasses;

    if (typeof htmlToImage === 'undefined') {
        console.error('html-to-image library is not loaded.');
        return;
    }

    // Calculate full dimensions
    const width = node.scrollWidth;
    const height = node.scrollHeight;

    htmlToImage.toPng(node, {
        width: width,
        height: height,
        style: {
            // Force full dimensions during capture
            width: width + 'px',
            height: height + 'px',
            maxWidth: 'none',
            maxHeight: 'none',
            overflow: 'visible' // Ensure content is not clipped
        },
        filter: function (node) {
            // Check if node has classList
            if (node.classList) {
                for (const cls of classesToExclude) {
                    if (node.classList.contains(cls)) {
                        return false;
                    }
                }
            }
            // Check ID
            if (idsToExclude.includes(node.id)) {
                return false;
            }
            return true;
        }
    })
        .then(function (dataUrl) {
            var link = document.createElement('a');
            link.download = 'calendar_export.png';
            link.href = dataUrl;
            link.click();
        })
        .catch(function (error) {
            console.error('oops, something went wrong!', error);
        });
}
