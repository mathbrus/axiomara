import React from 'react';
import Layout from '@/components/layout/Layout';
import TextBox from '@/components/common/TextBox';

const Home = () => {
  return (
    <Layout>
      <div className="py-12">
        <div className="max-w-3xl mx-auto">
          <h1 className="text-4xl font-bold text-gray-800 mb-8 text-center">
            DeepAlpha Research Platform
          </h1>
          
          <TextBox title="Welcome to DeepAlpha Research">
            <p className="mb-4">
              DeepAlpha Research is a comprehensive platform for analyzing and developing trading strategies. 
              Our platform provides powerful tools for market analysis and strategy optimization.
            </p>
            
            <p className="mb-4">
              Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore 
              et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut 
              aliquip ex ea commodo consequat.
            </p>
            
            <p className="mb-4">
              Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. 
              Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.
            </p>
            
            <p>
              Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium, 
              totam rem aperiam, eaque ipsa quae ab illo inventore veritatis et quasi architecto beatae vitae dicta sunt explicabo.
            </p>
          </TextBox>
        </div>
      </div>
    </Layout>
  );
};

export default Home; 