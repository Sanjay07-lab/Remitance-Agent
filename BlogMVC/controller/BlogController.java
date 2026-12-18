package controller;

import model.BlogPost;
import view.BlogView;

public class BlogController {
    private BlogPost model;
    private BlogView view;

    public BlogController(BlogPost model, BlogView view) {
        this.model = model;
        this.view = view;
    }

    public void updateView() {
        view.displayBlog(model);
    }
}
