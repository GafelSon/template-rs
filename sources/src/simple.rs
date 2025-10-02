//! Simple example demonstrating a basic Rust project structure
//! This is what template-rs generates

fn main() {
    println!("Hello from template-rs!");
    println!("This is an example of generated Rust code");
}

pub mod utils {
    pub fn greet(name: &str) -> String {
        format!("Hello, {}!", name)
    }

    pub fn calculate(a: i32, b: i32) -> i32 {
        a + b
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_greet() {
        assert_eq!(utils::greet("World"), "Hello, World!");
    }

    #[test]
    fn test_calculate() {
        assert_eq!(utils::calculate(2, 2), 4);
    }
}
