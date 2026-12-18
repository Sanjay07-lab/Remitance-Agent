package main;

import model.BlogPost;
import view.BlogView;
import controller.BlogController;

public class MainApp {
    public static void main(String[] args) {
        BlogPost post = new BlogPost(
            1,
            "MVC Architecture",
            "MVC separates application logic into Model, View, and Controller."
        );

        BlogView view = new BlogView();

        BlogController controller = new BlogController(post, view);

        controller.updateView();
    }
}