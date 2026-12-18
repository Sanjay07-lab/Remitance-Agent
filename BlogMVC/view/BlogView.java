package view;

import model.BlogPost;

public class BlogView {
    public void displayBlog(BlogPost post) {
        System.out.println("----- BLOG POST -----");
        System.out.println("ID: " + post.getId());
        System.out.println("Title: " + post.getTitle());
        System.out.println("Content: " + post.getContent());
        System.out.println("---------------------");
    }
}
