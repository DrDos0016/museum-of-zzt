export class Uploader
{
    constructor(root_selector, handler_function)
    {
        this.attachments = [];
        //this.file_widget = null;
        this.root_selector = root_selector;
        this.file_widget = "#" + $(this.root_selector).data("file-widget");
        this.max_files = parseInt($(this.root_selector).data("slots")) || 1;
        this.handler = handler_function;
        this.init();

    }

    init()
    {
        $(this.root_selector).click((event) => { this.click(event) });
        $(this.root_selector).on("dragover", (event) => { this.drag_over(event) });
        $(this.root_selector).on("dragleave", (event) => { this.drag_leave(event) });
        $(this.root_selector).on("drop", (event) => { this.drop(event) });
        $(this.file_widget).on("change", (event) => { this.click_upload(event) });
    }

    click(event)
    {
        $(this.file_widget).click();
    }

    click_upload(event)
    {
        this.attach_files($(this.file_widget)[0].files);
    }

    drag_over(event)
    {
        event.preventDefault();
        event.stopPropagation();
        $(this.root_selector).addClass("dragging");
    }

    drag_leave(event)
    {
        event.preventDefault();
        event.stopPropagation();
        $(this.root_selector).removeClass("dragging");
    }

    drop(event)
    {
        event.preventDefault();
        event.stopPropagation();
        $(this.root_selector).removeClass("dragging");

        const dt = event.originalEvent.dataTransfer;

        //this.attach_files(dt);
        this.attach_files(dt.files);
        return true;
    }

    attach_files(files)
    {
        let permit_attachments = true;

        // Uploading too many files
        if (files.length > this.max_files)
            return false;

        // Parsing individual files
        for (let i=0; i < files.length; i++)
        {
            let valid = this.handler(files[i]);
            if (! valid)
                permit_attachments = false;
        }

        if (permit_attachments)
            $(this.file_widget)[0].files = files;
    }

    get_filename_components(filename)
    {
        let dot = filename.lastIndexOf(".");
        let head = filename;
        let tail = '';

        if (dot != -1)
        {
            tail = filename.slice(dot);
            head = filename.slice(0, dot);
        }

        let ext = tail.toLowerCase();
        return {"head": head, "tail": tail, "ext": ext};
    }
}

export function handle_uploaded_media(file)
{
    // Uploader specific function
    let allowed_extensions = [".png", ".jpg", ".gif", ".webp"];
    let components = this.get_filename_components(file.name);

    // Require proper extension (this is naive)
    if (allowed_extensions.indexOf(components.ext) == -1)
        return false;

    $(this.root_selector).css("height", "20px");

    // Find an empty slot for image preview
    let preview;
    for (let i=0; i < this.max_files; i++)
    {
        let suffix = ""
        if (i > 0)
         suffix = "-" + i;
        preview = $("#uploaded-image-preview" + suffix)[0];
        let occupied = (preview.src ? true : false);

        if (! occupied)
            break;
    }
    preview.src = URL.createObjectURL(file);
    return true;
}
